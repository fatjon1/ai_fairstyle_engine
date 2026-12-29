# PROJECT: AI FILM PRODUCTION CONTROLLER

Build a production-grade AI filmmaking orchestration system.

## OBJECTIVE

Create long-form cinematic films using persistent characters, reusable visual assets, multiple video generation APIs and local video assembly.

Maximum generation budget: $50/month.

Priority: Balanced quality, character consistency and cost efficiency.

## 1. VIDEO PROVIDERS

Implement provider adapters:

Primary:
- Kling 4.0 Omni Reference API.
- Use reference images, elements and voice profiles where supported.
- Reserve for hero scenes and important character performances.

Secondary:
- fal.ai MiniMax H3 Max Reference-to-Video.
- Use for standard scenes and reference-based generation.

Do not assume providers have identical capabilities or billing.

## 2. CHARACTER MANAGEMENT

Every character must have:
- Permanent character ID.
- Detailed physical description.
- Face reference images.
- Front, profile and full-body references.
- Clothing configurations.
- Voice profile.
- Character version.
- Approved reference assets.

Never regenerate approved character references unnecessarily.

## 3. FILM PRODUCTION

Implement:
- Screenplay generation.
- Scene breakdown.
- Shot planning.
- Storyboard generation.
- Scene reference management.
- Video generation.
- Scene approval.
- Final assembly.

All scenes must reference the same Project Bible.

## 4. CREDIT MANAGEMENT

Hard monthly spending limit: $50.

Implement:
- Provider-specific pricing configuration.
- Pre-generation cost estimation.
- Actual API cost tracking.
- Monthly spending ledger.
- Per-film budget.
- Per-scene budget.
- Maximum retry count: 1 by default.
- Manual approval before expensive generation.

Never submit an API request if it exceeds the available budget.

Never automatically retry failed generations without checking whether they were billed.

## 5. VIDEO GENERATION STRATEGY

- Use 720p for initial generation.
- Use image-to-video or reference-to-video when possible.
- Generate 5–8 second clips where appropriate.
- Use 1080p only for selected final shots.
- Reuse static images with local camera animation for nonessential scenes.
- Reuse approved environments and assets.
- Never regenerate an entire sequence to fix one shot.

## 6. LOCAL POST-PRODUCTION

Use FFmpeg for:
- Scene concatenation.
- Audio synchronization.
- Voiceover.
- Music.
- Subtitles.
- Color and aspect ratio conversion.
- Final rendering.

## 7. TECHNICAL ARCHITECTURE

Python + FastAPI.
SQLite initially.
MCP server for Antigravity.
Provider adapters with isolated API keys.
Asynchronous generation queue.
Local asset storage.
JSON scene manifests.
CSV and database generation logs.

## 8. DASHBOARD

Display:
- Monthly budget.
- Actual spending.
- Remaining balance.
- Cost per scene.
- Generation history.
- Character library.
- Film production progress.

## 9. SECURITY

Keep API keys in environment variables.
Never expose credentials to the AI prompts.
Never commit secrets to Git.

## IMPLEMENTATION RULE

Build in stages:
1. Project structure and database.
2. Provider adapters.
3. Budget manager.
4. Character library.
5. MCP tools.
6. Film workflow.
7. Local assembler.
8. Dashboard.

First inspect the available provider API documentation and verify all endpoints and prices. Do not invent API parameters.

Do not generate paid video content during development. Use mock responses until I approve the first real API test.