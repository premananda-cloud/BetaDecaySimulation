#ifndef EVENTACTION_HH
#define EVENTACTION_HH

#include "G4UserEventAction.hh"

// Records the generated electron energies of each event.
class EventAction : public G4UserEventAction {
public:
    void EndOfEventAction(const G4Event* event) override;
};

#endif
