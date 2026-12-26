#include "ActionInitialization.hh"
#include "EventAction.hh"
#include "PrimaryGeneratorAction.hh"
#include "RunAction.hh"

void ActionInitialization::Build() const {
    SetUserAction(new PrimaryGeneratorAction(fConfig, fDetector));
    SetUserAction(new RunAction(fConfig));
    SetUserAction(new EventAction());
}

void ActionInitialization::BuildForMaster() const {
    SetUserAction(new RunAction(fConfig));
}
