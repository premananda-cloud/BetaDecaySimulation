#ifndef PHYSICSLIST_HH
#define PHYSICSLIST_HH

#include "G4VModularPhysicsList.hh"

// Electromagnetic physics for electrons and photons in germanium.
class PhysicsList : public G4VModularPhysicsList {
public:
    PhysicsList();
};

#endif
