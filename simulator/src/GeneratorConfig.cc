#include "GeneratorConfig.hh"

GeneratorConfig::GeneratorConfig() {
    fMessenger = std::make_unique<G4GenericMessenger>(this, "/bb/", "Double beta decay generator");

    auto& isotopeCmd = fMessenger->DeclareProperty("isotope", isotope, "Decaying isotope, e.g. Ge76");
    isotopeCmd.command->SetToBeBroadcasted(false);

    auto& modeCmd = fMessenger->DeclareProperty("mode", mode, "Decay mode");
    modeCmd.SetCandidates("2nubb 0nubb");
    modeCmd.command->SetToBeBroadcasted(false);
}
