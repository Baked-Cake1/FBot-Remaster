import os, subprocess
ROOT = r"C:\Users\Blake\Documents\_Projects\P\Project FBot"
APP_CSPROJ = os.path.join(ROOT, "FBot-Remaster", "FNFBot20", "FNFBot20.csproj")
API_CSPROJ = os.path.join(ROOT, "FNFDataAPI", "FNFDataAPI", "FNFDataAPI.csproj")
SLN = os.path.join(ROOT, "FBot-Remaster", "FNFBot20.sln")

open(APP_CSPROJ, "w", encoding="utf-8").write(r'''<Project Sdk="Microsoft.NET.Sdk">

  <PropertyGroup>
    <OutputType>WinExe</OutputType>
    <TargetFramework>net8.0-windows</TargetFramework>
    <UseWindowsForms>true</UseWindowsForms>
    <RootNamespace>FNFBot20</RootNamespace>
    <AssemblyName>FNFBot20</AssemblyName>
    <ApplicationIcon>FNFBotIcon.ico</ApplicationIcon>
    <Nullable>disable</Nullable>
    <ImplicitUsings>disable</ImplicitUsings>
    <PlatformTarget>x64</PlatformTarget>
    <GenerateAssemblyInfo>false</GenerateAssemblyInfo>
    <Deterministic>true</Deterministic>
  </PropertyGroup>

  <ItemGroup>
    <ProjectReference Include="..\..\FNFDataAPI\FNFDataAPI\FNFDataAPI.csproj" />
    <PackageReference Include="Newtonsoft.Json" Version="13.0.4" />
  </ItemGroup>

</Project>
''')

open(API_CSPROJ, "w", encoding="utf-8").write(r'''<Project Sdk="Microsoft.NET.Sdk">

  <PropertyGroup>
    <TargetFramework>net8.0</TargetFramework>
    <AssemblyName>FNFDataAPI</AssemblyName>
    <RootNamespace>FridayNightFunkin</RootNamespace>
    <Nullable>disable</Nullable>
    <ImplicitUsings>disable</ImplicitUsings>
    <GenerateAssemblyInfo>false</GenerateAssemblyInfo>
  </PropertyGroup>

  <ItemGroup>
    <PackageReference Include="Newtonsoft.Json" Version="13.0.4" />
  </ItemGroup>

</Project>
''')
print("csproj files written")
r = subprocess.run(["dotnet", "sln", SLN, "add", API_CSPROJ], capture_output=True, text=True)
print("sln add exit", r.returncode, (r.stdout + r.stderr).strip()[-400:])
