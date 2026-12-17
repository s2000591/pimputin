cmake_minimum_required(VERSION 3.21)
project(Tyopaja VERSION 0.1.1 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

find_package(Qt6 REQUIRED COMPONENTS Widgets Multimedia Test)

# Harmoniaydin (GPT:n alue) samasta reposta: sävelet, intervallit ja sävellajit tulevat sieltä.
set(BUILD_TESTING_TALTEEN ${BUILD_TESTING})
set(BUILD_TESTING OFF)
# Työpaja ei käytä ytimen JSON-sovitinta: ei haeta sen kirjastoa verkosta.
set(HARMONIA_JSON OFF CACHE BOOL "" FORCE)
add_subdirectory(../harmonia harmonia)
set(BUILD_TESTING ${BUILD_TESTING_TALTEEN})

# Vasta ytimen jälkeen: harmoniaydin ei käytä Qt:ta eikä tarvitse moc-käsittelyä.
set(CMAKE_AUTOMOC ON)

# Logiikka ilman ikkunoita: malli, sointumerkit ja äänen laskenta. Testattavissa sellaisenaan.
add_library(paja_ydin STATIC
    src/kappale.cpp src/kappale.h
    src/sointumerkki.cpp src/sointumerkki.h
    src/syntetisaattori.cpp src/syntetisaattori.h
    src/tutorteksti.cpp src/tutorteksti.h
)
target_include_directories(paja_ydin PUBLIC src)
target_link_libraries(paja_ydin PUBLIC harmonia Qt6::Core)

add_library(paja_ikkuna STATIC
    src/paaikkuna.cpp src/paaikkuna.h src/versio.h
    src/trackeri.cpp src/trackeri.h
    src/pianorulla.cpp src/pianorulla.h
    src/soitin.cpp src/soitin.h
)
target_link_libraries(paja_ikkuna PUBLIC paja_ydin Qt6::Widgets Qt6::Multimedia)

add_executable(Tyopaja WIN32 src/main.cpp)
target_link_libraries(Tyopaja PRIVATE paja_ikkuna)

enable_testing()
add_executable(paja_testit tests/testit.cpp)
target_link_libraries(paja_testit PRIVATE paja_ikkuna Qt6::Test)
add_test(NAME paja_testit COMMAND paja_testit)
# Ikkunatestit ajetaan ilman näyttöä (CI:ssä ei ole työpöytää).
set_tests_properties(paja_testit PROPERTIES ENVIRONMENT "QT_QPA_PLATFORM=offscreen")

# Kehitystyökalu: pääikkuna kuvaksi ilman näyttöä.
add_executable(paja_kuvaa tests/kuvaa.cpp)
target_link_libraries(paja_kuvaa PRIVATE paja_ikkuna)

if(MSVC)
    foreach(kohde paja_ydin paja_ikkuna Tyopaja paja_testit paja_kuvaa)
        target_compile_options(${kohde} PRIVATE /utf-8 /W3)
    endforeach()
else()
    foreach(kohde paja_ydin paja_ikkuna Tyopaja paja_testit paja_kuvaa)
        target_compile_options(${kohde} PRIVATE -Wall -Wextra)
    endforeach()
endif()
