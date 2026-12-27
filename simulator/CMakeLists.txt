cmake_minimum_required(VERSION 3.16)
project(BetaDecaySimulation LANGUAGES CXX)

option(WITH_GEANT4_UIVIS "Build with Geant4 UI and visualization drivers" ON)
if(WITH_GEANT4_UIVIS)
  find_package(Geant4 11 REQUIRED ui_all vis_all)
else()
  find_package(Geant4 11 REQUIRED)
endif()
include(${Geant4_USE_FILE})
find_package(BxDecay0 1.2 REQUIRED CONFIG)

add_executable(BetaDecaySimulation
  src/main.cc
  src/ActionInitialization.cc
  src/CrystalSD.cc
  src/DetectorConstruction.cc
  src/EventAction.cc
  src/GeneratorConfig.cc
  src/PhysicsList.cc
  src/PrimaryGeneratorAction.cc
  src/RunAction.cc
)
target_compile_features(BetaDecaySimulation PRIVATE cxx_std_17)
target_include_directories(BetaDecaySimulation PRIVATE include)
target_link_libraries(BetaDecaySimulation PRIVATE ${Geant4_LIBRARIES} BxDecay0::BxDecay0)

# Macros sit next to the executable so it can be run from the build folder.
foreach(macro run.mac run_0nubb.mac run_tail.mac vis.mac init_vis.mac)
  configure_file(macros/${macro} ${PROJECT_BINARY_DIR}/${macro} COPYONLY)
endforeach()

enable_testing()
find_package(Python3 REQUIRED COMPONENTS Interpreter)
add_test(NAME generator
         COMMAND Python3::Interpreter ${PROJECT_SOURCE_DIR}/tests/test_generator.py
                 $<TARGET_FILE:BetaDecaySimulation>)
add_test(NAME analysis
         COMMAND Python3::Interpreter ${PROJECT_SOURCE_DIR}/../analysis/test_analysis.py
                 $<TARGET_FILE:BetaDecaySimulation>)
add_test(NAME orchestrator
         COMMAND Python3::Interpreter ${PROJECT_SOURCE_DIR}/../presentor/tests/test_orchestrator.py
                 $<TARGET_FILE:BetaDecaySimulation>)
add_test(NAME web
         COMMAND Python3::Interpreter ${PROJECT_SOURCE_DIR}/../presentor/tests/test_web.py
                 $<TARGET_FILE:BetaDecaySimulation>)
add_test(NAME results
         COMMAND Python3::Interpreter ${PROJECT_SOURCE_DIR}/../presentor/tests/test_results.py
                 $<TARGET_FILE:BetaDecaySimulation>)
add_test(NAME study
         COMMAND Python3::Interpreter ${PROJECT_SOURCE_DIR}/../presentor/tests/test_study.py
                 $<TARGET_FILE:BetaDecaySimulation>)
add_test(NAME ease
         COMMAND Python3::Interpreter ${PROJECT_SOURCE_DIR}/../presentor/tests/test_ease.py
                 $<TARGET_FILE:BetaDecaySimulation>)
add_test(NAME detector
         COMMAND Python3::Interpreter ${PROJECT_SOURCE_DIR}/tests/test_detector.py
                 $<TARGET_FILE:BetaDecaySimulation>)

install(TARGETS BetaDecaySimulation DESTINATION bin)
