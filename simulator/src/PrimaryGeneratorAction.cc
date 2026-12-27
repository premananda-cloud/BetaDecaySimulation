#include "PrimaryGeneratorAction.hh"
#include "DetectorConstruction.hh"
#include "GeneratorConfig.hh"

#include "G4AutoLock.hh"
#include "G4Electron.hh"
#include "G4Event.hh"
#include "G4Gamma.hh"
#include "G4Positron.hh"
#include "G4PrimaryParticle.hh"
#include "G4PrimaryVertex.hh"
#include "G4SystemOfUnits.hh"
#include "Randomize.hh"

#include <bxdecay0/decay0_generator.h>
#include <bxdecay0/event.h>

#include <exception>
#include <random>

namespace {

G4Mutex initMutex = G4MUTEX_INITIALIZER;

// Events draw from Geant4's engine, which is reseeded for every event.
struct Geant4Random : bxdecay0::i_random {
    double operator()() override { return G4UniformRand(); }
};

// Initialization must not consume the event's random numbers, otherwise the
// first event on each thread would depend on the thread layout.
struct InitRandom : bxdecay0::i_random {
    std::mt19937 engine{12345};
    double operator()() override {
        return std::uniform_real_distribution<double>(0.0, 1.0)(engine);
    }
};

G4ParticleDefinition* ToGeant4(const bxdecay0::particle& particle) {
    if (particle.is_electron()) return G4Electron::Definition();
    if (particle.is_positron()) return G4Positron::Definition();
    if (particle.is_gamma()) return G4Gamma::Definition();
    G4Exception("PrimaryGeneratorAction", "BB002", FatalException,
                "BxDecay0 produced an unsupported particle type");
    return nullptr;
}

}  // namespace

PrimaryGeneratorAction::PrimaryGeneratorAction(const GeneratorConfig& config,
                                               const DetectorConstruction& detector)
    : fConfig(config), fDetector(detector) {}

PrimaryGeneratorAction::~PrimaryGeneratorAction() = default;

void PrimaryGeneratorAction::Configure() {
    // The energy range applies to 2nubb only.
    const G4double esumMin = fConfig.mode == "2nubb" ? fConfig.esumMin : 0.0;
    if (fDecay0 && fIsotope == fConfig.isotope && fMode == fConfig.mode && fEsumMin == esumMin) return;

    G4AutoLock lock(&initMutex);
    fIsotope = fConfig.isotope;
    fMode = fConfig.mode;
    fEsumMin = esumMin;
    try {
        fDecay0 = std::make_unique<bxdecay0::decay0_generator>();
        fDecay0->set_decay_category(bxdecay0::decay0_generator::DECAY_CATEGORY_DBD);
        fDecay0->set_decay_isotope(fIsotope);
        fDecay0->set_decay_dbd_level(0);  // daughter ground state
        // 0nubb here means the light neutrino mass mechanism.
        fDecay0->set_decay_dbd_mode(fMode == "0nubb" ? bxdecay0::DBDMODE_1
                                                     : bxdecay0::DBDMODE_4);
        // BxDecay0 works in MeV; the upper limit is above any decay energy.
        if (fEsumMin > 0) fDecay0->set_decay_dbd_esum_range(fEsumMin / MeV, 5.0);
        InitRandom random;
        fDecay0->initialize(random);
        fToAllEvents = fEsumMin > 0 ? fDecay0->get_to_all_events() : 1.0;
    } catch (const std::exception& error) {
        const G4String message = "Cannot set up " + fIsotope + " " + fMode + ": " + error.what();
        G4Exception("PrimaryGeneratorAction", "BB001", FatalException, message);
    }
}

void PrimaryGeneratorAction::GeneratePrimaries(G4Event* event) {
    Configure();

    Geant4Random random;
    bxdecay0::event decay;
    fDecay0->shoot(random, decay);

    // All particles of one decay start from the same point in the crystal.
    const G4ThreeVector position = fDetector.SamplePoint();

    for (const auto& particle : decay.get_particles()) {
        const G4double time = particle.has_time() ? particle.get_time() * s : 0.0;
        auto* vertex = new G4PrimaryVertex(position, time);
        vertex->SetPrimary(new G4PrimaryParticle(ToGeant4(particle),
                                                 particle.get_px() * MeV,
                                                 particle.get_py() * MeV,
                                                 particle.get_pz() * MeV));
        event->AddPrimaryVertex(vertex);
    }
}
