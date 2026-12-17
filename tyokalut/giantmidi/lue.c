// Lukee MIDI-tiedostot (lista stdinistä), kirjoittaa nuotit binäärinä: fileid(i32) onset(f32 s) dur(f32 s) pitch(u8) vel(u8) pad(u16)
// Oletus (tarkistettu): 384 tpb, tempo 500000 -> 768 tikkiä/s. Poikkeavat raportoidaan stderriin.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef struct { int32_t f; float on, dur; uint8_t p, v; uint16_t pad; } N;
static uint32_t be32(unsigned char*p){return (p[0]<<24)|(p[1]<<16)|(p[2]<<8)|p[3];}
int main(int argc,char**argv){
  FILE*out=fopen(argv[1],"wb"); char path[4096]; int fid=0; long total=0;
  while(fgets(path,sizeof path,stdin)){
    path[strcspn(path,"\n")]=0;
    FILE*f=fopen(path,"rb"); if(!f){fprintf(stderr,"ei aukea %s\n",path);fid++;continue;}
    fseek(f,0,SEEK_END); long sz=ftell(f); fseek(f,0,SEEK_SET);
    unsigned char*d=malloc(sz); fread(d,1,sz,f); fclose(f);
    if(sz<14||memcmp(d,"MThd",4)){fprintf(stderr,"huono %s\n",path);free(d);fid++;continue;}
    int tpb=(d[12]<<8)|d[13]; double tps=tpb*2.0; // 120 bpm
    long pos=8+be32(d+4);
    while(pos+8<=sz){
      if(memcmp(d+pos,"MTrk",4)){break;}
      uint32_t len=be32(d+pos+4); long p=pos+8, end=p+len; pos=end;
      uint32_t t=0; int status=0; float on[128]; uint8_t vel[128]; for(int i=0;i<128;i++)on[i]=-1;
      while(p<end){
        uint32_t dt=0; unsigned char c; do{c=d[p++]; dt=(dt<<7)|(c&0x7f);}while(c&0x80); t+=dt;
        if(d[p]&0x80) status=d[p++];
        if(status==0xFF){ int type=d[p++]; uint32_t l=0; do{c=d[p++]; l=(l<<7)|(c&0x7f);}while(c&0x80);
          if(type==0x51){ uint32_t tempo=(d[p]<<16)|(d[p+1]<<8)|d[p+2]; if(tempo!=500000||t!=0) fprintf(stderr,"tempo %u t=%u %s\n",tempo,t,path);} p+=l; }
        else if(status==0xF0||status==0xF7){ uint32_t l=0; do{c=d[p++]; l=(l<<7)|(c&0x7f);}while(c&0x80); p+=l; }
        else { int hi=status&0xF0; int a=d[p++]; int b=0; if(hi!=0xC0&&hi!=0xD0) b=d[p++];
          double sec=t/tps;
          if(hi==0x90&&b>0){ if(on[a]>=0){N n={fid,on[a],(float)sec-on[a],a,vel[a],0};fwrite(&n,sizeof n,1,out);total++;} on[a]=sec; vel[a]=b; }
          else if(hi==0x80||(hi==0x90&&b==0)){ if(on[a]>=0){N n={fid,on[a],(float)sec-on[a],a,vel[a],0};fwrite(&n,sizeof n,1,out);total++; on[a]=-1;} }
        }
      }
    }
    free(d); fid++;
  }
  fclose(out); fprintf(stderr,"tiedostoja %d nuotteja %ld\n",fid,total); return 0;
}
