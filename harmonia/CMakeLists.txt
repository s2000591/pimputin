cmake_minimum_required(VERSION 3.20)
project(harmonia VERSION 0.0.11 LANGUAGES CXX)

add_library(harmonia STATIC src/savel.cpp src/intervalli.cpp src/savellaji.cpp src/murtoluku.cpp src/nuotti.cpp src/sointu.cpp src/saveljoukko.cpp src/sopivat_soinnut.cpp)
target_include_directories(harmonia PUBLIC include)
target_compile_features(harmonia PUBLIC cxx_std_20)
set_target_properties(harmonia PROPERTIES CXX_EXTENSIONS OFF)

# Varoitukset koskevat vain omia kohteita, eivät kirjaston käyttäjiä.
function(harmonia_varoitukset kohde)
    if(MSVC)
        target_compile_options(${kohde} PRIVATE /W4 /WX /utf-8)
    elseif(CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang")
        target_compile_options(${kohde} PRIVATE -Wall -Wextra -Wpedantic -Werror)
    endif()
endfunction()
harmonia_varoitukset(harmonia)

include(CTest)
if(BUILD_TESTING)
    add_executable(savel_testit testit/savel_testit.cpp)
    target_link_libraries(savel_testit PRIVATE harmonia)
    set_target_properties(savel_testit PROPERTIES CXX_EXTENSIONS OFF)
    harmonia_varoitukset(savel_testit)
    add_test(NAME savel COMMAND savel_testit)

    add_executable(intervalli_testit testit/intervalli_testit.cpp)
    target_link_libraries(intervalli_testit PRIVATE harmonia)
    set_target_properties(intervalli_testit PROPERTIES CXX_EXTENSIONS OFF)
    harmonia_varoitukset(intervalli_testit)
    add_test(NAME intervalli COMMAND intervalli_testit)

    add_executable(savellaji_testit testit/savellaji_testit.cpp)
    target_link_libraries(savellaji_testit PRIVATE harmonia)
    set_target_properties(savellaji_testit PROPERTIES CXX_EXTENSIONS OFF)
    harmonia_varoitukset(savellaji_testit)
    add_test(NAME savellaji COMMAND savellaji_testit)

    add_executable(aika_testit testit/aika_testit.cpp)
    target_link_libraries(aika_testit PRIVATE harmonia)
    set_target_properties(aika_testit PROPERTIES CXX_EXTENSIONS OFF)
    harmonia_varoitukset(aika_testit)
    add_test(NAME aika COMMAND aika_testit)

    add_executable(sointu_testit testit/sointu_testit.cpp)
    target_link_libraries(sointu_testit PRIVATE harmonia)
    set_target_properties(sointu_testit PROPERTIES CXX_EXTENSIONS OFF)
    harmonia_varoitukset(sointu_testit)
    add_test(NAME sointu COMMAND sointu_testit)

    add_executable(saveljoukko_testit testit/saveljoukko_testit.cpp)
    target_link_libraries(saveljoukko_testit PRIVATE harmonia)
    set_target_properties(saveljoukko_testit PROPERTIES CXX_EXTENSIONS OFF)
    harmonia_varoitukset(saveljoukko_testit)
    add_test(NAME saveljoukko COMMAND saveljoukko_testit)

    add_executable(sopivat_soinnut_testit testit/sopivat_soinnut_testit.cpp)
    target_link_libraries(sopivat_soinnut_testit PRIVATE harmonia)
    set_target_properties(sopivat_soinnut_testit PROPERTIES CXX_EXTENSIONS OFF)
    harmonia_varoitukset(sopivat_soinnut_testit)
    add_test(NAME sopivat_soinnut COMMAND sopivat_soinnut_testit)
endif()

# JSON on erillinen sovitin, ei harmonia-kirjaston riippuvuus.
option(HARMONIA_JSON "Build JSON adapter and CLI" ON)
if(HARMONIA_JSON)
    include(FetchContent)
    if(POLICY CMP0135)
        cmake_policy(SET CMP0135 NEW)
    endif()
    # nlohmann/json 3.11.3, MIT, otsikkotiedostokirjasto.
    # Julkaisijan ilmoittama SHA-256 tarkistetaan ennen purkamista.
    set(JSON_BuildTests OFF CACHE INTERNAL "")
    set(JSON_Install OFF CACHE INTERNAL "")
    FetchContent_Declare(nlohmann_json
        URL https://github.com/nlohmann/json/releases/download/v3.11.3/json.tar.xz
        URL_HASH SHA256=d6c65aca6b1ed68e7a182f4757257b107ae403032760ed6ef121c9d55e81757d
    )
    FetchContent_MakeAvailable(nlohmann_json)

    add_library(harmonia_json STATIC src/json.cpp)
    target_link_libraries(harmonia_json PUBLIC harmonia nlohmann_json::nlohmann_json)
    set_target_properties(harmonia_json PROPERTIES CXX_EXTENSIONS OFF)
    harmonia_varoitukset(harmonia_json)

    add_executable(harmonia-cli tyokalu/main.cpp)
    target_link_libraries(harmonia-cli PRIVATE harmonia_json)
    set_target_properties(harmonia-cli PROPERTIES CXX_EXTENSIONS OFF)
    harmonia_varoitukset(harmonia-cli)

    if(BUILD_TESTING)
        add_executable(json_testit testit/json_testit.cpp)
        target_link_libraries(json_testit PRIVATE harmonia_json)
        set_target_properties(json_testit PROPERTIES CXX_EXTENSIONS OFF)
        harmonia_varoitukset(json_testit)
        add_test(NAME json COMMAND json_testit)
        add_test(NAME cli COMMAND ${CMAKE_COMMAND}
            -DCLI=$<TARGET_FILE:harmonia-cli>
            -P ${CMAKE_CURRENT_SOURCE_DIR}/testit/cli_testit.cmake)
    endif()
endif()
