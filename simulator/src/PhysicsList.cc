#include "PhysicsList.hh"

#include "G4DecayPhysics.hh"
#include "G4EmStandardPhysics_option4.hh"
#include "G4SystemOfUnits.hh"

PhysicsList::PhysicsList() {
    RegisterPhysics(new G4EmStandardPhysics_option4());  // most accurate standard EM set
    RegisterPhysics(new G4DecayPhysics());               // particle definitions and decays
    SetDefaultCutValue(0.1 * mm);
}
