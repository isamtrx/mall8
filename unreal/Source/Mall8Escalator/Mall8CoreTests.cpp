#include "Misc/AutomationTest.h"

#if WITH_DEV_AUTOMATION_TESTS

#include "HAL/FileManager.h"
#include "Misc/Paths.h"

#include "Mall8SlotStorage.h"
#include "mall8/director.h"

// Runs the core inside the engine, on Unreal's own file layer.
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FMall8CoreRunTest, "Mall8.Core.Run",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FMall8CoreRunTest::RunTest(const FString& Parameters)
{
    const FString Directory = FPaths::Combine(FPaths::ProjectIntermediateDir(), TEXT("Mall8CoreTest"));
    IFileManager::Get().DeleteDirectory(*Directory, false, true);

    const mall8::Catalog Catalog = {{"A01", 1}, {"A02", 1}, {"A03", 1}};
    FMall8SlotStorage Storage(Directory);
    mall8::RunStore Store(Storage);
    mall8::RunDirector Director(Catalog, Store);

    TestTrue(TEXT("empty storage"), Director.Resume() == mall8::LoadStatus::Empty);
    TestTrue(TEXT("new run written"), Director.NewRun(8));
    TestTrue(TEXT("witness shown"), Director.ConfirmPresented(1, ""));
    TestTrue(TEXT("witness ends"), Director.EndTutorial(1));

    for (int32 Step = 0; Step < 8; ++Step)
    {
        const uint64 Visit = Director.State().visit.id;
        const std::string Shown = Director.AnomalyToPresent();
        TestTrue(TEXT("visit shown"), Director.ConfirmPresented(Visit, Shown));
        const mall8::Route Route = Shown.empty() ? mall8::Route::Descent : mall8::Route::Return;
        const mall8::Verdict Verdict = Director.Commit(Visit, Route);
        TestTrue(TEXT("verdict accepted and saved"), Verdict.accepted && Verdict.saved && Verdict.commitment.correct);
        TestFalse(TEXT("no second verdict"), Director.Commit(Visit, Route).accepted);

        mall8::RunDirector Reloaded(Catalog, Store);
        TestTrue(TEXT("reload"), Reloaded.Resume() == mall8::LoadStatus::Loaded);
        TestTrue(TEXT("reload keeps the destination"), Reloaded.State().visit.level == 7 - Step);
        TestTrue(TEXT("reload keeps the draw"), Reloaded.State().visit.drawn == Director.State().visit.drawn);
    }
    TestTrue(TEXT("ground floor"), Director.State().phase == mall8::Phase::GroundFloor);

    IFileManager::Get().DeleteDirectory(*Directory, false, true);
    return true;
}

#endif
