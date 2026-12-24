#include "Mall8DemoHUD.h"

#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "Mall8DemoMode.h"

void AMall8DemoHUD::DrawHUD()
{
    Super::DrawHUD();
    const AMall8DemoMode* Mode = GetWorld() ? GetWorld()->GetAuthGameMode<AMall8DemoMode>() : nullptr;
    if (!Canvas || !Mode)
    {
        return;
    }

    const float Width = Canvas->ClipX;
    const float Height = Canvas->ClipY;
    const float Scale = FMath::Clamp(FMath::Min(Width / 1280.0f, Height / 720.0f), 0.6f, 2.0f);
    const FLinearColor Ink(0.98f, 0.95f, 0.87f);
    const FString Title = Mode->PanelTitle();
    if (!Title.IsEmpty())
    {
        DrawRect(FLinearColor(0.025f, 0.055f, 0.048f, 0.93f), 0.0f, 0.0f, Width, Height);
        const float Left = FMath::Max(26.0f * Scale, (Width - 850.0f * Scale) / 2.0f);
        float Top = Height * 0.20f;
        DrawText(TEXT("MALL8"), FLinearColor(0.69f, 0.82f, 0.75f), Left, Top,
            GEngine->GetMediumFont(), Scale);
        Top += 34.0f * Scale;
        DrawText(Title, Ink, Left, Top, GEngine->GetLargeFont(), 1.08f * Scale);
        Top += 56.0f * Scale;
        for (const FString& Line : Mode->PanelLines())
        {
            DrawText(Line, Ink, Left, Top, GEngine->GetMediumFont(), Scale);
            Top += 30.0f * Scale;
        }
        return;
    }

    const auto Caption = [this, Width, Height, Scale, &Ink](const FString& Line, float Baseline)
    {
        if (Line.IsEmpty())
        {
            return;
        }
        float TextWidth = 0.0f;
        float TextHeight = 0.0f;
        UFont* Font = GEngine->GetMediumFont();
        GetTextSize(Line, TextWidth, TextHeight, Font, Scale);
        const float X = (Width - TextWidth) * 0.5f;
        const float Y = Height * Baseline;
        DrawRect(FLinearColor(0.025f, 0.055f, 0.048f, 0.85f),
            X - 11.0f * Scale, Y - 5.0f * Scale, TextWidth + 22.0f * Scale, TextHeight + 10.0f * Scale);
        DrawText(Line, Ink, X, Y, Font, Scale);
    };
    Caption(Mode->NoticeText(), 0.79f);
    Caption(Mode->SubtitleText(), 0.88f);
}
