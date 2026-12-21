using UnrealBuildTool;
public class SafeFactoryUE : ModuleRules
{
    public SafeFactoryUE(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PublicDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine", "InputCore" });
        PrivateDependencyModuleNames.AddRange(new string[] { "ApplicationCore", "Json", "Slate", "SlateCore", "RenderCore", "RHI", "ImageWrapper", "PhysicsCore", "ProceduralMeshComponent" });
        if (Target.Platform == UnrealTargetPlatform.Win64 && Target.Type == TargetType.Game)
        {
            PrivateDependencyModuleNames.AddRange(new string[] {
                "AVCodecsCore", "PixelCapture", "PixelStreaming2Core", "PixelStreaming2"
            });
            PublicSystemLibraries.AddRange(new string[] {
                "d3d11.lib", "dxgi.lib", "mfplat.lib", "mfuuid.lib", "wmcodecdspuuid.lib",
                "ole32.lib", "oleaut32.lib", "strmiids.lib", "uuid.lib"
            });
        }
    }
}
