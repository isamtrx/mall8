#include "Mall8DemoStage.h"

#include "Components/AudioComponent.h"
#include "Components/SceneComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Engine/PostProcessVolume.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/Actor.h"
#include "GameFramework/PlayerController.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Sound/AmbientSound.h"

namespace
{
const FName FloorSign(TEXT("Mall8.Demo.FloorSign"));
const FName LowerSign(TEXT("Mall8.Demo.LowerSign"));
const FName LearnSign(TEXT("Mall8.Demo.LearnSign"));
const FName Manikin(TEXT("Mall8.Demo.Manikin"));
const FName ManikinCollision(TEXT("Mall8.Demo.ManikinCollision"));
const FName ManikinOut(TEXT("Mall8.Demo.ManikinOut"));
const FName Basin(TEXT("Mall8.Demo.Basin"));
const FName BasinNear(TEXT("Mall8.Demo.BasinNear"));
const FName FloorDigit(TEXT("Mall8.Demo.FloorDigit"));
const FName LowPassage(TEXT("Mall8.Demo.LowPassage"));
const FName HighCover(TEXT("Mall8.Demo.HighCover"));
const FName NearLook(TEXT("Mall8.Demo.NearLook"));
const FName UpperHall(TEXT("Mall8.Demo.UpperHall"));
const FName PlanDot(TEXT("Mall8.Demo.PlanDot"));
constexpr double PlanDotStep = 10.57;
const FName VoidFloor(TEXT("Mall8.Demo.Void"));
const FName Curtain(TEXT("Mall8.Demo.Curtain"));
const FName Announce(TEXT("Mall8.Demo.Announce"));
const FName Ticket(TEXT("Mall8.Demo.Ticket"));
const FName TicketShort(TEXT("Mall8.Demo.TicketShort"));
const FName JointCurtain(TEXT("Mall8.Demo.JointCurtain"));
const FName JointAnnounce(TEXT("Mall8.Demo.JointAnnounce"));
const FName JointTicket(TEXT("Mall8.Demo.JointTicket"));
const FName CurtainAudio(TEXT("Mall8.Demo.Audio.Curtain"));
const FName AnnounceAudio(TEXT("Mall8.Demo.Audio.Announce"));
const FName TicketAudio(TEXT("Mall8.Demo.Audio.Ticket"));
const FName ChimeAudio(TEXT("Mall8.Demo.Audio.Chime"));

const FName StageTags[] = {FloorSign, LowerSign, LearnSign, Manikin, ManikinCollision, ManikinOut, Basin,
    BasinNear, FloorDigit, LowPassage, HighCover, NearLook, UpperHall, PlanDot, VoidFloor, Curtain, Announce, Ticket, TicketShort, JointCurtain, JointAnnounce, JointTicket,
    CurtainAudio, AnnounceAudio, TicketAudio, ChimeAudio};
const FName MutableTags[] = {FloorSign, LowerSign, LearnSign, Manikin, ManikinCollision, ManikinOut, Basin, BasinNear, PlanDot, VoidFloor,
    Curtain, Announce, Ticket, TicketShort};

mall8::Vec3 ToStagePoint(const FVector& Value)
{
    return {Value.X, Value.Y, Value.Z};
}

FText ToText(const std::string& Label)
{
    return FText::FromString(UTF8_TO_TCHAR(Label.c_str()));
}
}

FMall8DemoStage::FMall8DemoStage(UWorld& World)
{
#if !UE_BUILD_SHIPPING
    bTrace = FParse::Param(FCommandLine::Get(), TEXT("Mall8DemoTrace")) ||
        FParse::Param(FCommandLine::Get(), TEXT("Mall8DemoQA"));
#endif
    for (TActorIterator<AActor> It(&World); It; ++It)
    {
        AActor* Actor = *It;
        for (const FName Tag : StageTags)
        {
            if (Actor->ActorHasTag(Tag))
            {
                Groups.FindOrAdd(Tag).Add(Actor);
            }
        }
    }
    // The fountain and its decorative floor move independently of the walkable RDC.
    for (const auto& Ref : Group(Basin))
    {
        if (AActor* Actor = Ref.Get())
        {
            if (USceneComponent* Root = Actor->GetRootComponent(); Root && Root->GetMobility() != EComponentMobility::Movable)
            {
                Root->SetMobility(EComponentMobility::Movable);
            }
        }
    }
    for (const FName Tag : MutableTags)
    {
        for (const auto& Ref : Group(Tag))
        {
            if (AActor* Actor = Ref.Get())
            {
                FBaseline& State = Baselines.FindOrAdd(Actor);
                State.Actor = Actor;
                State.Transform = Actor->GetActorTransform();
                State.bHidden = Actor->IsHidden();
                State.bCollision = Actor->GetActorEnableCollision();
                if (const auto* Text = Actor->FindComponentByClass<UTextRenderComponent>())
                {
                    State.Text = Text->Text;
                    State.bHasText = true;
                }
            }
        }
    }
}

const FMall8DemoStage::FActorGroup& FMall8DemoStage::Group(FName Tag) const
{
    static const FActorGroup Empty;
    if (const FActorGroup* Found = Groups.Find(Tag))
    {
        return *Found;
    }
    return Empty;
}

AActor* FMall8DemoStage::First(FName Tag) const
{
    for (const auto& Ref : Group(Tag))
    {
        if (AActor* Actor = Ref.Get())
        {
            return Actor;
        }
    }
    return nullptr;
}

bool FMall8DemoStage::HasText(FName Tag) const
{
    for (const auto& Ref : Group(Tag))
    {
        if (const AActor* Actor = Ref.Get())
        {
            if (Actor->FindComponentByClass<UTextRenderComponent>())
            {
                return true;
            }
        }
    }
    return false;
}

bool FMall8DemoStage::HasAudio(FName Tag) const
{
    for (const auto& Ref : Group(Tag))
    {
        if (const AAmbientSound* Actor = Cast<AAmbientSound>(Ref.Get()))
        {
            if (const UAudioComponent* Audio = Actor->GetAudioComponent(); Audio && Audio->Sound)
            {
                return true;
            }
        }
    }
    return false;
}

bool FMall8DemoStage::HasMovableActors(FName Tag) const
{
    if (Group(Tag).IsEmpty()) return false;
    for (const auto& Ref : Group(Tag))
    {
        const AActor* Actor = Ref.Get();
        const USceneComponent* Root = Actor ? Actor->GetRootComponent() : nullptr;
        if (!Root || Root->GetMobility() != EComponentMobility::Movable)
        {
            return false;
        }
    }
    return true;
}

void FMall8DemoStage::SetText(FName Tag, const FText& Text) const
{
    for (const auto& Ref : Group(Tag))
    {
        if (AActor* Actor = Ref.Get())
        {
            if (auto* Sign = Actor->FindComponentByClass<UTextRenderComponent>())
            {
                Sign->SetText(Text);
            }
        }
    }
}

void FMall8DemoStage::SetVisible(FName Tag, bool bVisible) const
{
    for (const auto& Ref : Group(Tag))
    {
        if (AActor* Actor = Ref.Get())
        {
            const FBaseline* Baseline = Baselines.Find(Actor);
            Actor->SetActorHiddenInGame(!bVisible);
            Actor->SetActorEnableCollision(bVisible && Baseline && Baseline->bCollision);
        }
    }
}

void FMall8DemoStage::SetAudio(FName Tag, bool bPlaying) const
{
    for (const auto& Ref : Group(Tag))
    {
        if (AAmbientSound* Actor = Cast<AAmbientSound>(Ref.Get()))
        {
            if (UAudioComponent* Audio = Actor->GetAudioComponent())
            {
                if (bPlaying)
                {
                    Audio->Play();
                }
                else if (Audio->IsPlaying())
                {
                    Audio->Stop();
                }
            }
        }
    }
}

bool FMall8DemoStage::Resolve(const std::string& AnomalyId)
{
    if (AnomalyId == "A01") return HasText(LowerSign);
    if (AnomalyId == "A02") return HasMovableActors(Manikin) && First(Manikin) && First(ManikinCollision) && First(ManikinOut);
    if (AnomalyId == "A03") return HasMovableActors(Basin) && First(VoidFloor);
    if (AnomalyId == "A04") return HasMovableActors(Curtain) && First(JointCurtain) && HasAudio(CurtainAudio);
    if (AnomalyId == "A05") return HasText(Announce) && First(JointAnnounce) && HasAudio(AnnounceAudio);
    if (AnomalyId == "A06") return HasMovableActors(Ticket) && First(TicketShort) && First(JointTicket) && HasAudio(TicketAudio);
    return false;
}

void FMall8DemoStage::ApplyNormal(int Level)
{
    ActiveId.Reset();
    SetVisible(LearnSign, bTutorial && bLearnReady);
    SetVisible(TicketShort, true);
    SetVisible(Ticket, false);
    SetVisible(Basin, true);
    SetVisible(BasinNear, true);
    SetDigit(Level);
    for (const auto& Ref : Group(PlanDot))
    {
        const FBaseline* Baseline = Baselines.Find(Ref.Get());
        if (Baseline) Ref->SetActorLocation(Baseline->Transform.GetLocation() - FVector(0, 0, (8 - Level) * PlanDotStep));
    }
    SetVisible(VoidFloor, false);
    SetText(FloorSign, ToText(mall8::PillarLabel(Level)));
    SetText(LowerSign, ToText(mall8::LowerLandingLabel(Level, "")));

    if (Level >= 1 && Level < 8)
    {
        const FVector Offset(0.0, 0.0, (8 - Level) * 320.0);
        for (const auto& Ref : Group(Basin))
        {
            if (AActor* Actor = Ref.Get())
            {
                if (const FBaseline* Baseline = Baselines.Find(Actor))
                {
                    Actor->SetActorLocation(Baseline->Transform.GetLocation() + Offset);
                }
            }
        }
    }
}

bool FMall8DemoStage::ApplyAnomaly(const std::string& AnomalyId, int Level)
{
    if (!Resolve(AnomalyId)) return false;
    ActiveId = UTF8_TO_TCHAR(AnomalyId.c_str());
    if (AnomalyId == "A01")
    {
        SetText(LowerSign, ToText(mall8::LowerLandingLabel(Level, AnomalyId)));
    }
    else if (AnomalyId == "A02")
    {
        AActor* Actor = First(Manikin);
        AActor* Destination = First(ManikinOut);
        if (!Actor || !Destination) return false;
        const FVector TargetLocation = Destination->GetActorLocation();
        const FRotator TargetRotation = Destination->GetActorRotation();
        if (!Actor->SetActorLocationAndRotation(TargetLocation, TargetRotation, false, nullptr, ETeleportType::TeleportPhysics) ||
            !Actor->GetActorLocation().Equals(TargetLocation, 0.1f) || !Actor->GetActorRotation().Equals(TargetRotation, 0.1f))
        {
            UE_LOG(LogTemp, Error, TEXT("MALL8_DEMO_STAGE A02 could not move the figure to its anchor"));
            return false;
        }
        Actor->SetActorEnableCollision(false);
        AActor* Collider = First(ManikinCollision);
        if (!Collider) return false;
        Collider->SetActorEnableCollision(false);
        if (Actor->GetActorEnableCollision() || Collider->GetActorEnableCollision()) return false;
    }
    else if (AnomalyId == "A03")
    {
        SetVisible(Basin, false);
        SetVisible(BasinNear, false);
        SetVisible(VoidFloor, true);
    }
    return true;
}

void FMall8DemoStage::ArmEvents(std::uint64_t VisitId)
{
    ActiveVisit = VisitId;
    AActor* Joint = nullptr;
    if (ActiveId == TEXT("A04")) Joint = First(JointCurtain);
    if (ActiveId == TEXT("A05")) Joint = First(JointAnnounce);
    if (ActiveId == TEXT("A06")) Joint = First(JointTicket);
    if (Joint)
    {
        const FVector Forward = Joint->GetActorForwardVector().GetSafeNormal2D();
        const FVector Right = FVector::CrossProduct(FVector::UpVector, Forward);
        const mall8::GatePlane Plane{ToStagePoint(Joint->GetActorLocation()), ToStagePoint(Forward), ToStagePoint(Right),
            ActiveId == TEXT("A06") ? 520.0 : 275.0, 155.0};
        Trigger = MakeUnique<mall8::PassageTrigger>(Plane);
    }
    Trace(TEXT("presented"));
}

void FMall8DemoStage::BeginEvent()
{
    EventSeconds = 0.0f;
    if (ActiveId == TEXT("A04"))
    {
        SetAudio(CurtainAudio, true);
        EventSubtitle = TEXT("[Trois impulsions de rideau métallique]");
    }
    else if (ActiveId == TEXT("A05"))
    {
        SetText(Announce, FText::FromString(TEXT("Étage vide · 0 personne")));
        SetAudio(AnnounceAudio, true);
        EventSubtitle = TEXT("[Annonce] Le dernier client a quitté cet étage.");
    }
    else if (ActiveId == TEXT("A06"))
    {
        SetVisible(TicketShort, false);
        SetVisible(Ticket, true);
        SetAudio(TicketAudio, true);
        EventSubtitle = TEXT("[L’imprimante de caisse se met en marche]");
    }
    Trace(TEXT("triggered"));
}

void FMall8DemoStage::Tick(float DeltaSeconds, const FVector& Position)
{
    ChimeSeconds = FMath::Max(0.0f, ChimeSeconds - DeltaSeconds);
    // The street lies under the opening hall: nothing of the hall may show in its sky.
    if (const int32 Street = Position.Z < -1200.0 ? 1 : 0; Street != StreetView)
    {
        StreetView = Street;
        for (const auto& Ref : Group(UpperHall))
        {
            const AActor* Actor = Ref.Get();
            if (USceneComponent* Root = Actor ? Actor->GetRootComponent() : nullptr) Root->SetVisibility(Street == 0, true);
        }
    }
    // The opening hall has its own grading. It fades in with the camera, on the upper floor only.
    for (const auto& Ref : Group(NearLook))
    {
        APostProcessVolume* Volume = Cast<APostProcessVolume>(Ref.Get());
        const APlayerController* Controller = Volume ? Volume->GetWorld()->GetFirstPlayerController() : nullptr;
        if (Controller && Controller->PlayerCameraManager)
        {
            const FVector Eye = Controller->PlayerCameraManager->GetCameraLocation();
            Volume->BlendWeight = Eye.Z > -100.0 && Eye.Z < 900.0 ?
                static_cast<float>(FMath::SmoothStep(1300.0, 1700.0, Eye.X)) : 0.0f;
        }
    }
    // The lower corridor crosses the open atrium. It only exists for the eye once the player is down there.
    if (const int32 Lower = Position.Z < 285.0 ? 1 : 0; Lower != LowerView)
    {
        LowerView = Lower;
        for (const auto& Ref : Group(LowPassage)) if (AActor* Actor = Ref.Get()) Actor->SetActorHiddenInGame(Lower == 0);
        for (const auto& Ref : Group(HighCover)) if (AActor* Actor = Ref.Get()) Actor->SetActorHiddenInGame(Lower == 1);
    }
    if (EventSeconds < 0 && Trigger && Trigger->Update(ToStagePoint(Position)))
    {
        BeginEvent();
    }
    if (EventSeconds < 0)
    {
        return;
    }

    const float PreviousSeconds = EventSeconds;
    EventSeconds += DeltaSeconds;
    if (ActiveId == TEXT("A04"))
    {
        if (PreviousSeconds < 1.5f)
        {
            for (const auto& Ref : Group(Curtain))
            {
                if (AActor* Actor = Ref.Get())
                {
                    if (const FBaseline* Baseline = Baselines.Find(Actor))
                    {
                        const FVector Offset(0.0, 0.0, -224.0 * mall8::CurtainLowered(EventSeconds));
                        Actor->SetActorLocation(Baseline->Transform.GetLocation() + Offset);
                    }
                }
            }
        }
        if (PreviousSeconds < 1.5f && EventSeconds >= 1.5f)
        {
            SetAudio(CurtainAudio, false);
            Trace(TEXT("settled"));
        }
    }
    else if (ActiveId == TEXT("A06") && mall8::TicketMotorRunning(PreviousSeconds))
    {
        for (const auto& Ref : Group(Ticket))
        {
            if (AActor* Actor = Ref.Get())
            {
                if (const FBaseline* Baseline = Baselines.Find(Actor))
                {
                    const double Length = FMath::Max(0.025, mall8::TicketUnrolled(EventSeconds));
                    FVector Scale = Baseline->Transform.GetScale3D();
                    Scale.Z *= Length;
                    Actor->SetActorScale3D(Scale);
                }
            }
        }
        if (!mall8::TicketMotorRunning(EventSeconds))
        {
            SetAudio(TicketAudio, false);
            Trace(TEXT("settled"));
        }
    }
}

void FMall8DemoStage::StopEvents()
{
    Trigger.Reset();
    EventSeconds = -1.0f;
    ChimeSeconds = 0.0f;
    EventSubtitle.Reset();
    for (const FName Tag : {CurtainAudio, AnnounceAudio, TicketAudio, ChimeAudio})
    {
        SetAudio(Tag, false);
    }
}

bool FMall8DemoStage::RestoreProperties()
{
    bool bRestored = true;
    for (const auto& Entry : Baselines)
    {
        const FBaseline& State = Entry.Value;
        if (AActor* Actor = State.Actor.Get())
        {
            if (!Actor->GetActorTransform().Equals(State.Transform))
            {
                Actor->SetActorTransform(State.Transform, false, nullptr, ETeleportType::TeleportPhysics);
            }
            Actor->SetActorHiddenInGame(State.bHidden);
            Actor->SetActorEnableCollision(State.bCollision);
            if (auto* Sign = Actor->FindComponentByClass<UTextRenderComponent>())
            {
                Sign->SetText(State.Text);
            }
            const auto* Sign = Actor->FindComponentByClass<UTextRenderComponent>();
            bRestored = bRestored && Actor->GetActorTransform().Equals(State.Transform, 0.1f) &&
                Actor->IsHidden() == State.bHidden && Actor->GetActorEnableCollision() == State.bCollision &&
                ((!State.bHasText && !Sign) || (State.bHasText && Sign && Sign->Text.EqualTo(State.Text)));
        }
        else bRestored = false;
    }
    Trace(TEXT("restored"));
    ActiveId.Reset();
    return bRestored;
}

void FMall8DemoStage::DestroyTemporaries()
{
    // All changes are applied to tagged level actors and restored; no runtime actors are spawned.
}

void FMall8DemoStage::SetTutorial(bool bInTutorial)
{
    bTutorial = bInTutorial;
}

void FMall8DemoStage::SetLearnReady(bool bReady)
{
    bLearnReady = bReady;
    SetVisible(LearnSign, bTutorial && bLearnReady);
}

void FMall8DemoStage::SetDigit(int Level) const
{
    for (const auto& Ref : Group(FloorDigit))
    {
        const AActor* Actor = Ref.Get();
        UStaticMeshComponent* Mesh = Actor ? Actor->FindComponentByClass<UStaticMeshComponent>() : nullptr;
        for (int32 Index = 0; Mesh && Index < Mesh->GetNumMaterials(); ++Index)
        {
            const UMaterialInterface* Material = Mesh->GetMaterial(Index);
            float Current = 0.0f;
            if (Material && Material->GetScalarParameterValue(FName(TEXT("Chiffre")), Current))
            {
                if (UMaterialInstanceDynamic* Dynamic = Mesh->CreateDynamicMaterialInstance(Index))
                {
                    Dynamic->SetScalarParameterValue(TEXT("Chiffre"), static_cast<float>(Level));
                }
            }
        }
    }
}

void FMall8DemoStage::Teleported()
{
    if (Trigger)
    {
        Trigger->Teleported();
    }
}

void FMall8DemoStage::PlayChime()
{
    ChimeSeconds = 2.4f;
    SetAudio(ChimeAudio, true);
}

FString FMall8DemoStage::Subtitle() const
{
    if (ChimeSeconds > 0) return TEXT("[Carillon du palier]");
    return EventSeconds >= 0 && EventSeconds < 5.0f ? EventSubtitle : FString();
}

void FMall8DemoStage::Trace(const TCHAR* Event) const
{
    if (bTrace)
    {
        UE_LOG(LogTemp, Display, TEXT("MALL8_DEMO_STAGE %s visit=%llu anomaly=%s"),
            Event, static_cast<unsigned long long>(ActiveVisit), ActiveId.IsEmpty() ? TEXT("Normal") : *ActiveId);
    }
}
