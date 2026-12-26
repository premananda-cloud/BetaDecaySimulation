#ifndef EVENTACTION_HH
#define EVENTACTION_HH

#include "G4UserEventAction.hh"

// Writes one row per event: what was generated and what the crystal absorbed.
class EventAction : public G4UserEventAction {
public:
    void EndOfEventAction(const G4Event* event) override;
};

#endif
