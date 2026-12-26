#ifndef RUNACTION_HH
#define RUNACTION_HH

#include "G4UserRunAction.hh"

class G4Run;
class GeneratorConfig;

// Books the event table and writes it to a ROOT file.
class RunAction : public G4UserRunAction {
public:
    explicit RunAction(const GeneratorConfig& config);

    void BeginOfRunAction(const G4Run*) override;
    void EndOfRunAction(const G4Run*) override;

private:
    const GeneratorConfig& fConfig;
};

#endif
