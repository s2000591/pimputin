# Hakee Työpajan uusimman onnistuneen Windows-buildin GitHubista ja purkaa sen kansioon
# C:\dev\tyopaja (vanha versio korvataan). Asetukset ovat rekisterissä, joten ne säilyvät.
# Omat .paja.json-tiedostot kannattaa pitää muualla kuin tässä kansiossa.
# Vaatii GitHub CLI:n (winget install GitHub.cli) ja kertaalleen: gh auth login
#
# Kaytto:  hae-tyopaja.ps1                     main
#          hae-tyopaja.ps1 -Haara jokin-haara  muu haara

param(
    [string]$Haara = "main",
    [string]$Kohde = "C:\dev\tyopaja"
)

$Repo = "s2000591/pimputin"
$Paketti = "Tyopaja-Windows"

$ajo = gh run list -R $Repo -w Tyopaja -b $Haara -s success -L 1 --json databaseId,headSha | ConvertFrom-Json
if (-not $ajo) { Write-Host "Ei onnistunutta buildia haarassa $Haara." -ForegroundColor Red; exit 1 }
$runId = $ajo.databaseId
$sha = $ajo.headSha.Substring(0, 7)

$tmp = Join-Path $env:TEMP "tyopaja-build"
if (Test-Path $tmp) { Remove-Item $tmp -Recurse -Force -ErrorAction Stop }
gh run download $runId -R $Repo -n $Paketti -D $tmp
if ($LASTEXITCODE -ne 0 -or -not (Test-Path (Join-Path $tmp "Tyopaja.exe"))) {
    Write-Host "Lataus epaonnistui." -ForegroundColor Red
    exit 1
}

# Kaynnissa oleva ohjelma lukitsee tiedostot: suljetaan se ensin (kysyy tallentamattomista).
$alku = $Kohde.TrimEnd('\') + '\'
$kaynnissa = Get-Process -Name "Tyopaja" -ErrorAction SilentlyContinue |
             Where-Object { $_.Path -and $_.Path.StartsWith($alku, [StringComparison]::OrdinalIgnoreCase) }
if ($kaynnissa) {
    Write-Host "Suljetaan kaynnissa oleva Tyopaja (tallenna muutokset, jos se kysyy)..." -ForegroundColor Yellow
    $kaynnissa | ForEach-Object { $_.CloseMainWindow() | Out-Null }
    $kaynnissa | ForEach-Object { $_.WaitForExit(60000) | Out-Null }
    if ($kaynnissa | Where-Object { -not $_.HasExited }) {
        Write-Host "Tyopaja on yha auki, ei korvata. Sulje se ja aja uudelleen." -ForegroundColor Red
        exit 1
    }
}

# Varmistus: kohdekansiosta ei poisteta kayttajan omia tiedostoja.
if (Test-Path $Kohde) {
    $omat = Get-ChildItem $Kohde -Recurse -Filter *.paja.json -ErrorAction SilentlyContinue
    if ($omat) {
        Write-Host "Kansiossa $Kohde on omia .paja.json-tiedostoja. Siirra ne muualle ja aja uudelleen:" -ForegroundColor Red
        $omat | ForEach-Object { Write-Host "  $($_.FullName)" }
        exit 1
    }
    Remove-Item $Kohde -Recurse -Force -ErrorAction Stop
}
New-Item -ItemType Directory -Force -Path (Split-Path $Kohde) | Out-Null
Move-Item $tmp $Kohde -ErrorAction Stop

Write-Host "Valmis: $Kohde\Tyopaja.exe ($Haara, $sha, build $runId)" -ForegroundColor Green
$vastaus = Read-Host "Kaynnistetaanko Tyopaja nyt? (k/e)"
if ($vastaus -eq "k") { Start-Process (Join-Path $Kohde "Tyopaja.exe") }
