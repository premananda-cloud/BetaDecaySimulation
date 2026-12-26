#ifndef GENERATORCONFIG_HH
#define GENERATORCONFIG_HH

#include "G4GenericMessenger.hh"
#include "globals.hh"
#include <memory>

// Settings chosen in macros. Set on the master thread between runs and only
// read by the workers during a run.
class GeneratorConfig {
public:
    GeneratorConfig();

    G4String isotope = "Ge76";
    G4String mode = "2nubb";  // "2nubb" or "0nubb"

private:
    std::unique_ptr<G4GenericMessenger> fMessenger;
};

#endif
