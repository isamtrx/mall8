from pathlib import Path

import unreal


ROOT = "/Game/Mall8"
SOURCE = Path(__file__).resolve().parents[1] / "SourceArt"
EDITOR = unreal.MaterialEditingLibrary
ASSETS = unreal.get_editor_subsystem(unreal.EditorAssetSubsystem)


def import_texture(name, filename, clamp=False, *, resolution=1024, compression=None):
    texture = unreal.load_asset(f"{ROOT}/Textures/{name}") if ASSETS.does_asset_exist(
        f"{ROOT}/Textures/{name}"
    ) else None
    if texture:
        return texture

    source = SOURCE / filename
    assert source.is_file(), f"Texture introuvable : {source}"
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", str(source))
    task.set_editor_property("destination_path", f"{ROOT}/Textures")
    task.set_editor_property("destination_name", name)
    task.set_editor_property("automated", True)
    task.set_editor_property("save", True)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    imported = task.get_editor_property("imported_object_paths")
    assert imported, f"Import impossible : {source}"
    texture = unreal.load_asset(imported[0])
    if isinstance(texture, unreal.Texture2D):
        texture.set_editor_property("power_of_two_mode", unreal.TexturePowerOfTwoSetting.STRETCH_TO_POWER_OF_TWO)
    texture.set_editor_property("max_texture_size", resolution)
    if compression:
        texture.set_editor_property("srgb", False)
        texture.set_editor_property("compression_settings", compression)
    if clamp and isinstance(texture, unreal.Texture2D):
        texture.set_editor_property("address_x", unreal.TextureAddress.TA_CLAMP)
        texture.set_editor_property("address_y", unreal.TextureAddress.TA_CLAMP)
    assert ASSETS.save_loaded_asset(texture)
    return texture


def scanned_material(directory, label, albedo, normal, roughness, resolution=1024):
    root = Path("PBR") / directory
    settings = unreal.TextureCompressionSettings
    return {
        "texture": import_texture(f"T_{label}_BC", root / albedo, resolution=resolution),
        "normal_texture": import_texture(
            f"T_{label}_N", root / normal, resolution=resolution, compression=settings.TC_NORMALMAP,
        ),
        "roughness_texture": import_texture(
            f"T_{label}_R", root / roughness, resolution=resolution, compression=settings.TC_MASKS,
        ),
    }


# Use one clean portion of the scan for the stone, and model the aligned joints
# separately in world space so the upper galleries and atrium share the same grid.
LIMESTONE_UVS = """
    float2 tile = Position.xy / 74.0;
    float2 mirrored = abs(2.0 * frac(tile * 0.5 + 0.5) - 1.0);
    return float2(0.366, 0.022) + mirrored * float2(0.246, 0.165);
"""

# Approximate radiance from the glazed planes seen by a reflected floor ray.
# The same profile serves the first-flight shops and the modular atrium storefronts.
SHOP_REFLECTION = """
float Mall8ShopRadiance(float span, float height, float halfWidth, float split,
                        float softness, float display, float spotStep, float centerSpot)
{
    float aperture = (1.0 - smoothstep(halfWidth - softness, halfWidth + softness, abs(span)))
                   * smoothstep(6.0 - 0.30 * softness, 15.0 + 0.43 * softness, height)
                   * (1.0 - smoothstep(227.0 - 0.55 * softness, 235.0 + softness, height));
    float trim = min(abs(abs(span) - halfWidth), abs(abs(span) - split));
    float frame = 1.0 - 0.65 * (1.0 - smoothstep(1.7, 4.0 + 0.56 * softness, trim));

    float pair = abs(abs(span) - spotStep);
    float spotDistance = lerp(pair, min(abs(span), pair), centerSpot);
    float track = (1.0 - smoothstep(9.0, 27.0 + softness, spotDistance))
                * (1.0 - smoothstep(7.0, 25.0 + softness, abs(height - 216.0)));
    float trimGlow = (1.0 - smoothstep(8.0, 20.0 + 0.65 * softness, abs(height - 218.0)));
    float plinth = (1.0 - smoothstep(12.0, 46.0 + softness, abs(height - 41.0)))
                 * (1.0 - smoothstep(17.0, 49.0 + softness, abs(abs(span) - 0.40 * halfWidth)));
    float diffuse = 0.22 + 0.11 * smoothstep(37.0, 204.0, height);

    return aperture * frame * lerp(0.055, diffuse + 0.73 * track + 0.15 * trimGlow + 0.23 * plinth, display);
}
"""

# The first flight uses a different set of ceiling fixtures from the balconies.
FIRST_FLIGHT_FINISH = """
    float upper = step(160.0, Position.z);
    float upperPillar = length(xy - float2(248.333, -286.0)) - 45.0;
    float bay = clamp(round((xy.x - 552.5) / 365.0), 0.0, 4.0);
    float repeatPillar = length(xy - float2(552.5 + 365.0 * bay, 545.0)) - 32.5;
    float upperPot = length(xy - float2(548.0, 442.0)) - 31.0;
    float leftGallery = abs(xy.y + 527.0) + max(0.0, xy.x - 730.0) * 2.0;
    float lowerPillar = length(xy - float2(1068.0, 216.0)) - 54.0;
    float lowerPot = length(xy - float2(918.0, 285.0)) - 18.0;
    float facade = abs(xy.x - 987.0);
    float contact = lerp(min(min(lowerPillar, lowerPot), facade),
                         min(min(upperPillar, repeatPillar), min(upperPot, leftGallery)), upper);
    float railSkirt = abs(abs(xy.y) - 115.0);
    float stairShade = (1.0 - smoothstep(18.0, 82.0, railSkirt))
                     * (1.0 - smoothstep(540.0, 715.0, xy.x)) * (1.0 - upper);
    float shading = lerp(0.56, 1.0, smoothstep(0.0, 57.0, contact)) * (1.0 - stairShade * 0.20);
    float ceilingZ = lerp(266.0, 625.0, upper);
    float2 samplePoint = xy + (xy - Eye.xy) * ((ceilingZ - Position.z) / max(viewHeight, 45.0));
    samplePoint += Normal.xy * 14.0;
    float upperX = 360.0 * abs(frac((samplePoint.x + 340.0) / 360.0 + 0.5) - 0.5);
    float upperY = min(abs(samplePoint.y + 360.0), abs(samplePoint.y - 360.0));
    float lowerY = min(min(abs(samplePoint.y + 330.0), abs(samplePoint.y + 100.0)),
                       min(abs(samplePoint.y - 145.0), abs(samplePoint.y - 365.0)));
    float2 offset = lerp(float2(abs(samplePoint.x - 804.0), lowerY), float2(upperX, upperY), upper);
    float centerRow = 720.0 * abs(frac((samplePoint.x - 20.0) / 720.0 + 0.5) - 0.5);
    float2 rowOffset = float2(centerRow, abs(samplePoint.y));
    float ceilingBlur = 17.0 + Roughness * 83.0;
    float2 panelEdge = max(0.0, offset - float2(22.0, 17.0)) / ceilingBlur;
    float2 centerEdge = max(0.0, rowOffset - float2(22.0, 17.0)) / ceilingBlur;
    float lamps = max(0.39 * exp(-dot(panelEdge, panelEdge)), upper * 0.35 * exp(-dot(centerEdge, centerEdge)));

    // Shop planes are the front at Y=-528, the 33-degree upper vitrine, and X=978 downstairs.
    float2 displayCenter = float2(820.0, -358.0) + float2(-11.9821, 18.4508);
    float2 displayNormal = float2(-0.544639, 0.838671);
    float2 displayAxis = float2(0.838671, 0.544639);
    float3 faceRange = float3(xy.y + 528.0, dot(xy - displayCenter, displayNormal), 978.0 - xy.x);
    float3 facing = float3(-viewRay.y, -dot(viewRay.xy, displayNormal), viewRay.x);
    float3 rayDistance = max(0.0, faceRange) / max(0.025, facing);
    float3 active = float3(upper, upper, 1.0 - upper) * step(0.5, faceRange)
                  * smoothstep(0.025, 0.08, facing) * (1.0 - smoothstep(1450.0, 2020.0, rayDistance));
    float3 span = float3(xy.x - 260.0, dot(xy - displayCenter, displayAxis), xy.y + 211.0)
                + rayDistance * float3(viewRay.x, dot(viewRay.xy, displayAxis), viewRay.y);
    float3 height = Position.z + rayDistance * viewRay.z - float3(320.0, 320.0, 0.0);
    float3 softness = clamp(4.0 + rayDistance * Roughness * Roughness * 0.52
                            + 0.53 * max(fwidth(span), fwidth(height)), 5.0, 47.0);
    float shopLeft = Mall8ShopRadiance(span.x, height.x, 165.5, 55.3, softness.x, 1.0, 94.3, 1.0) * active.x;
    float shopAngle = Mall8ShopRadiance(span.y, height.y, 150.0, 50.1, softness.y, 1.0, 85.5, 1.0) * active.y;
    float shopLower = Mall8ShopRadiance(span.z, height.z, 135.0, 45.1, softness.z, 1.0, 77.0, 1.0) * active.z;
    float reflectedShops = max(shopLeft, max(shopAngle, shopLower));
"""

# Centers of the ceiling cassettes on the side galleries and the closing balcony.
COURT_LIGHT_PROFILE = """
    float courtRow = min(abs(hit.y - 2380.0), min(abs(hit.y - 3220.0), abs(hit.y - 4160.0)));
    float courtSide = max(min(abs(hit.x - 430.0), abs(hit.x - 1738.0)), courtRow * 1.14);
    float courtBack = max(min(abs(hit.x - 720.0), abs(hit.x - 1470.0)), abs(hit.y - 4875.0) * 1.14);
    float courtProfile = min(courtSide, courtBack);
"""

ATRIUM_FINISH = """
    float floorZ = round(Position.z / 320.0) * 320.0;
    float floorNumber = floorZ / 320.0 + 7.0;
    float ground = 1.0 - step(0.5, abs(floorNumber));
    float band = abs(xy.y - 1070.0);
    float vestibule = ground * smoothstep(1475.0, 1705.0, xy.x)
                    * (1.0 - smoothstep(151.0, 225.0, band));

    float westPilaster = length(xy - float2(498.0, 820.0)) - 28.5;
    float eastPilaster = length(xy - float2(1692.0, 1828.0)) - 28.5;
    float2 entrancePost = abs(xy - float2(1695.0, 1210.0)) - float2(23.0, 15.5);
    float portalPost = length(max(entrancePost, 0.0));
    float pillar = max(1.0 - smoothstep(0.0, 58.0, eastPilaster),
                     (1.0 - smoothstep(0.0, 58.0, westPilaster)) * (1.0 - step(7.5, floorNumber)));
    pillar = max(pillar, ground * (1.0 - smoothstep(0.0, 58.0, portalPost)));
    float basin = ground * (1.0 - smoothstep(0.0, 49.0, length(xy - float2(1060.0, 1375.0)) - 144.0));
    float wall = min(min(abs(xy.x - 480.0), abs(xy.x - 1710.0)),
                     min(abs(xy.y - 690.0), abs(xy.y - 2110.0)));
    float border = (1.0 - smoothstep(3.0, 57.0, wall)) * (1.0 - vestibule);
    float threshold = vestibule * (1.0 - smoothstep(0.0, 31.0, abs(band - 115.0)));
    float entranceShading = 1.0 - max(max(pillar * 0.31, basin * 0.25),
                                      max(border * 0.18, threshold * 0.25));
    float longAtrium = smoothstep(2110.0, 2260.0, xy.y);
    float outerWall = min(min(abs(xy.x - 260.0), abs(xy.x - 1900.0)), abs(xy.y - 5030.0));
    float outerContact = 1.0 - smoothstep(4.0, 77.0, outerWall);
    float rim = min(min(abs(xy.x - 650.0), abs(xy.x - 1550.0)), abs(xy.y - 4710.0));
    float balconyRim = (1.0 - smoothstep(2.0, 42.0, rim)) * (1.0 - ground);
    float fountainRange = length(xy - float2(1100.0, 3800.0));
    float fountainSkirt = (1.0 - smoothstep(252.0, 334.0, fountainRange)) * ground;
    float pillarRow = min(abs(xy.y - 2645.0), min(abs(xy.y - 3585.0), abs(xy.y - 4525.0)));
    float pillarColumn = min(abs(xy.x - 353.0), abs(xy.x - 1807.0));
    float courtPost = 1.0 - smoothstep(25.0, 82.0, length(float2(pillarColumn, pillarRow)));
    float roomTone = 1.0 - 0.13 * smoothstep(2730.0, 4900.0, xy.y);
    float occlusion = max(max(outerContact * 0.27, balconyRim * 0.14),
                          max(fountainSkirt * 0.29, courtPost * 0.30));
    float shading = lerp(entranceShading, roomTone * (1.0 - occlusion), longAtrium);

    float ceilingZ = floorZ + 276.0;
    float2 samplePoint = xy + (xy - Eye.xy) * ((ceilingZ - Position.z) / max(viewHeight, 45.0));
    samplePoint += Normal.xy * 13.0;
    float2 lampA = abs(samplePoint - float2(610.0, 1060.0));
    float2 lampB = abs(samplePoint - float2(610.0, 1700.0));
    float2 lampC = abs(samplePoint - float2(1520.0, 1110.0));
    float2 lampD = abs(samplePoint - float2(1520.0, 1720.0));
    float2 nearest = min(float2(max(lampA.x, lampA.y * 1.13), max(lampB.x, lampB.y * 1.13)),
                         float2(max(lampC.x, lampC.y * 1.13), max(lampD.x, lampD.y * 1.13)));
    float panel = 1.0 - smoothstep(15.0, 63.0, min(nearest.x, nearest.y));
    float entryY = min(abs(samplePoint.y - 1070.0),
                       min(abs(samplePoint.y - 900.0), abs(samplePoint.y - 1255.0)));
    float galleryFixture = max(abs(samplePoint.x - 1640.0), entryY * 0.88);
    float canopyX = min(abs(samplePoint.x - 1790.0), abs(samplePoint.x - 1950.0));
    float canopyFixture = max(canopyX, abs(samplePoint.y - 1070.0) * 0.62);
    float entryLight = 1.0 - smoothstep(17.0, 67.0, min(galleryFixture, canopyFixture));
    float entranceLamps = lerp(0.52 * panel, max(0.28 * panel, 0.71 * entryLight), vestibule);
    float2 hit = samplePoint;
""" + COURT_LIGHT_PROFILE + """
    float courtBlur = 25.0 + Roughness * 102.0;
    float courtLamp = 0.46 * (1.0 - smoothstep(21.0, 29.0 + courtBlur, courtProfile));
    float fountainLightX = min(abs(hit.x - 863.0), abs(hit.x - 1337.0));
    float fountainLight = 0.35 * ground * (1.0 - smoothstep(22.0, 99.0,
                            max(fountainLightX, abs(hit.y - 3800.0) * 0.88)));
    float shopSide = 1.0 - smoothstep(50.0, 157.0, min(abs(xy.x - 323.0), abs(xy.x - 1837.0)));
    float shopParity = fmod(abs(floorNumber + step(1090.0, xy.x)), 2.0);
    float2 shopCenters = lerp(float2(2880.0, 3820.0), float2(3350.0, 4290.0), shopParity);
    float shopRange = min(abs(xy.y - shopCenters.x), abs(xy.y - shopCenters.y));
    float shopFloorSpill = 0.32 * shopSide * (1.0 - smoothstep(41.0, 145.0, shopRange));
    float fountainGlow = 0.19 * ground * smoothstep(184.0, 260.0, fountainRange)
                        * (1.0 - smoothstep(274.0, 513.0, fountainRange));
    float lamps = lerp(entranceLamps, max(courtLamp, fountainLight) + 0.56 * shopFloorSpill + fountainGlow, longAtrium);

    // From a balcony the nearby storefront is visible; at ground level either wall can be hit.
    float eastShop = lerp(step(1090.0, xy.x), step(0.0, viewRay.x), ground);
    float towardShop = eastShop * 2.0 - 1.0;
    float shopWall = lerp(323.0, 1837.0, eastShop);
    float pathToWall = (shopWall - xy.x) * towardShop;
    float frontFacing = viewRay.x * towardShop;
    float rayDistance = max(0.0, pathToWall) / max(0.025, frontFacing);
    float4 contact = float4(xy.y + rayDistance * viewRay.y, Position.z + rayDistance * viewRay.z - floorZ,
                            pathToWall, frontFacing);
    float bay = clamp(round((contact.x - 2410.0) / 470.0), 0.0, 5.0);
    float span = contact.x - (2410.0 + 470.0 * bay);
    float openBay = fmod(abs(floorNumber + eastShop + bay), 2.0);
    openBay *= step(0.5, bay) * (1.0 - step(4.5, bay));
    float softness = clamp(5.0 + rayDistance * Roughness * Roughness * 0.48
                           + 0.60 * max(fwidth(contact.x), fwidth(contact.y)), 5.0, 52.0);
    float shopVisibility = longAtrium * step(0.5, contact.z) * smoothstep(0.025, 0.085, contact.w)
                         * (1.0 - smoothstep(1100.0, 1810.0, rayDistance));
    float reflectedShops = Mall8ShopRadiance(span, contact.y, 229.5, 0.0, softness, openBay, 104.0, 0.0)
                         * shopVisibility;
"""

FLOOR_FINISH = """
    float walkable = smoothstep(0.57, 0.91, Normal.z);
    float2 subTile = frac(xy / 74.0);
    float2 jointDistance = min(subTile, 1.0 - subTile) * 74.0;
    float2 jointAA = max(fwidth(xy), 0.12);
    float2 face = smoothstep(float2(0.26, 0.26), 0.68 + jointAA * 0.55, jointDistance);
    float seams = (1.0 - min(face.x, face.y)) * (1.0 - smoothstep(2.0, 8.0, max(jointAA.x, jointAA.y)));
    float naturalVariation = 0.982 + 0.018 * sin(xy.x * 0.016 + xy.y * 0.009);
    float luminance = dot(Tiles, float3(0.2126, 0.7152, 0.0722));
    float3 glaze = lerp(Tiles, luminance * float3(1.026, 1.0, 0.965), 0.59);
    float3 stone = glaze * shading * naturalVariation * lerp(1.0, 0.64, seams);
    float grazing = 1.0 - saturate(dot(normalize(Eye - Position), Normal));
    float lightReflectance = lerp(0.13, 0.67, grazing * grazing);
    float shopReflectance = lerp(0.12, 0.78, grazing * grazing);
    float glazeMask = walkable * smoothstep(15.0, 62.0, viewHeight)
                    * lerp(0.65, 1.0, shading) * lerp(1.0, 0.40, seams);
    float3 lampsColor = lamps * lightReflectance * float3(0.93, 0.875, 0.80);
    float3 shopsColor = reflectedShops * shopReflectance * float3(1.0, 0.81, 0.57);
    ReflectedLight = glazeMask * (lampsColor + shopsColor);
    return lerp(float3(0.29, 0.25, 0.20), stone, walkable);
"""


COURT_WALL_TONE = """
    float floorZ = floor(Center.z / 320.0) * 320.0;
    float height = Position.z - floorZ;
    float storey = floorZ / 320.0 + 7.0;
    float sideWall = smoothstep(0.35, 0.72, abs(Normal.x));
    float lowContact = lerp(0.52, 1.0, smoothstep(1.0, 56.0, height));
    float highContact = 1.0 - 0.35 * smoothstep(190.0, 286.0, height);
    float farCourt = smoothstep(2980.0, 4940.0, Position.y);
    float3 coolStone = lerp(float3(0.91, 0.88, 0.82), float3(0.63, 0.70, 0.80), farCourt);

    float east = step(1090.0, Position.x);
    float alternating = fmod(abs(storey + east), 2.0);
    float2 shopCenters = lerp(float2(2880.0, 3820.0), float2(3350.0, 4290.0), alternating);
    float shopDistance = min(abs(Position.y - shopCenters.x), abs(Position.y - shopCenters.y));
    float windowSpill = (1.0 - smoothstep(49.0, 180.0, shopDistance)) * sideWall;
    windowSpill *= 1.0 - smoothstep(90.0, 147.0, abs(height - 141.0));

    float sideFixture = min(abs(Position.y - 2380.0),
                            min(abs(Position.y - 3220.0), abs(Position.y - 4160.0)));
    float backFixture = min(abs(Position.x - 810.0), abs(Position.x - 1370.0));
    float fixtureDistance = lerp(backFixture, sideFixture, sideWall);
    float fixtureSpill = (1.0 - smoothstep(11.0, 184.0, fixtureDistance))
                       * (1.0 - smoothstep(52.0, 171.0, abs(height - 185.0)));
    float3 warm = float3(0.193, 0.117, 0.051) * windowSpill;
    float3 lamp = lerp(float3(0.079, 0.079, 0.085), float3(0.088, 0.061, 0.035), sideWall) * fixtureSpill;
    return Stone * coolStone * lowContact * highContact + (warm + lamp) * lowContact;
"""

COURT_FASCIA_TONE = """
    float deckZ = floor((Center.z + 60.0) / 320.0) * 320.0;
    float depth = clamp(deckZ - Position.z, 0.0, 52.0);
    float overhang = lerp(0.85, 0.43, smoothstep(5.0, 42.0, depth));
    float edgeLight = (1.0 - smoothstep(1.0, 8.0, depth)) * 0.08;
    float along = lerp(Position.x, Position.y, smoothstep(0.38, 0.72, abs(Normal.x)));
    float panel = abs(frac(along / 152.0 + 0.5) - 0.5) * 152.0;
    float px = max(fwidth(along), 0.18);
    float seal = (1.0 - smoothstep(0.40, 0.85 + px * 0.57, panel)) *
                 (1.0 - smoothstep(2.0, 8.0, px));
    float farCourt = smoothstep(2900.0, 4960.0, Position.y);
    float3 cast = lerp(float3(0.93, 0.87, 0.79), float3(0.70, 0.77, 0.86), farCourt);
    return Stone * cast * (overhang + edgeLight) * (1.0 - 0.26 * seal);
"""


def make_surface(name, rgb, roughness, metallic=0.0, *, ambient=0.33, unlit=False,
                 pattern=None, texture=None, opacity=None, polished_floor=None,
                 reflectivity=0.0, texture_gain=None, column=False, normal_texture=None,
                 roughness_texture=None, bump=0.24, projection="walls", environment=None,
                 tone=None, animated_pattern=False, pattern_uses_uv=False, instanced=False,
                 edge_opacity=0.20, ceiling_reflection=None):
    directory = f"{ROOT}/Materials"
    path = f"{directory}/{name}"
    if ASSETS.does_asset_exist(path):
        material = unreal.load_asset(path)
        EDITOR.delete_all_material_expressions(material)
    else:
        material = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            name, directory, unreal.Material, unreal.MaterialFactoryNew()
        )
    assert material
    shading = unreal.MaterialShadingModel
    material.set_editor_property("shading_model", shading.MSM_UNLIT if unlit else shading.MSM_DEFAULT_LIT)
    if instanced:
        material.set_editor_property("used_with_instanced_static_meshes", True)

    def expression(cls, x, y, **properties):
        node = EDITOR.create_material_expression(material, cls, x, y)
        for key, value in properties.items():
            node.set_editor_property(key, value)
        return node

    def connect(node, shader_property):
        assert EDITOR.connect_material_property(node, "", shader_property)

    def custom(code, inputs_by_name, result, x, y, *, preamble=None, extra_output=None):
        inputs = []
        for input_name in inputs_by_name:
            custom_input = unreal.CustomInput()
            custom_input.set_editor_property("input_name", input_name)
            inputs.append(custom_input)
        node = expression(unreal.MaterialExpressionCustom, x, y, inputs=inputs, code=code, output_type=result)
        if preamble:
            node.set_editor_property("preamble", preamble)
        if extra_output:
            output_name, output_type = extra_output
            output = unreal.CustomOutput()
            output.set_editor_property("output_name", output_name)
            output.set_editor_property("output_type", output_type)
            node.set_editor_property("additional_outputs", [output])
        for input_name, source in inputs_by_name.items():
            assert EDITOR.connect_material_expressions(source, "", node, input_name)
        return node

    def color(value, x, y):
        return expression(
            unreal.MaterialExpressionConstant3Vector, x, y, constant=unreal.LinearColor(*value, 1)
        )

    def multiply(left, right, x, y):
        node = expression(unreal.MaterialExpressionMultiply, x, y)
        assert EDITOR.connect_material_expressions(left, "", node, "A")
        assert EDITOR.connect_material_expressions(right, "", node, "B")
        return node

    result_type = unreal.CustomMaterialOutputType
    location = expression(unreal.MaterialExpressionWorldPosition, -940, 0)
    normal = expression(unreal.MaterialExpressionPixelNormalWS, -940, 170)
    geometric = normal
    if normal_texture:
        material.set_editor_property("tangent_space_normal", False)
        vertex_normal = expression(unreal.MaterialExpressionVertexNormalWS, -1150, 360)
        geometric = expression(unreal.MaterialExpressionVertexInterpolator, -940, 360)
        assert EDITOR.connect_material_expressions(vertex_normal, "", geometric, "VS")

    def sample_2d(source, coordinates, x, y, kind=None):
        sample = expression(unreal.MaterialExpressionTextureSample, x, y, texture=source)
        if kind is not None:
            sample.set_editor_property("sampler_type", kind)
        assert EDITOR.connect_material_expressions(coordinates, "", sample, "UVs")
        return sample

    coordinates = None
    if pattern:
        origin = expression(unreal.MaterialExpressionObjectPositionWS, -860, 160)
        pattern_inputs = {"Position": location, "Center": origin, "Normal": geometric}
        if animated_pattern:
            pattern_inputs["Time"] = expression(unreal.MaterialExpressionTime, -940, 510)
        if pattern_uses_uv:
            pattern_inputs["UV"] = expression(unreal.MaterialExpressionTextureCoordinate, -940, 655)
        pattern_node = custom(
            pattern, pattern_inputs,
            result_type.CMOT_FLOAT2 if texture else result_type.CMOT_FLOAT3, -580, 0,
        )
        base = pattern_node
        if texture:
            coordinates = pattern_node
            base = sample_2d(texture, coordinates, -350, 0)
    elif texture:
        coordinates = expression(unreal.MaterialExpressionTextureCoordinate, -760, 0)
        base = sample_2d(texture, coordinates, -350, 0)
    else:
        base = color(rgb, -580, 0)
    if texture_gain:
        base = multiply(base, color(texture_gain, -570, 290), -130, 0)
    if tone:
        center = expression(unreal.MaterialExpressionObjectPositionWS, -840, 310)
        base = custom(tone, {"Position": location, "Center": center, "Stone": base, "Normal": normal},
                      result_type.CMOT_FLOAT3, 70, 0)

    if not unlit:
        rough = expression(unreal.MaterialExpressionConstant, -380, 240, r=roughness)
        if roughness_texture:
            mask = sample_2d(roughness_texture, coordinates, -520, 390, unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
            rough = custom(f"return clamp({roughness:.5f} * 0.72 + (Map.r - 0.3) * 0.26, 0.075, 0.93);",
                           {"Map": mask}, result_type.CMOT_FLOAT1, -130, 415)

    reflection = None
    if polished_floor:
        eye = expression(unreal.MaterialExpressionCameraPositionWS, -860, 340)
        floor_inputs = {
            "Position": location, "Eye": eye, "Tiles": base, "Normal": normal, "Roughness": rough,
        }
        layout = FIRST_FLIGHT_FINISH if polished_floor == "first_flight" else ATRIUM_FINISH
        floor_ray = """
            float2 xy = Position.xy;
            float viewHeight = Eye.z - Position.z;
            float3 mirrorNormal = normalize(lerp(float3(0.0, 0.0, 1.0), Normal, 0.17));
            float3 viewRay = reflect(normalize(Position - Eye), mirrorNormal);
        """
        finish = custom(
            floor_ray + layout + FLOOR_FINISH,
            floor_inputs, result_type.CMOT_FLOAT3, -130, 0, preamble=SHOP_REFLECTION,
            extra_output=("ReflectedLight", result_type.CMOT_FLOAT3),
        )
        base = finish
        reflection = expression(unreal.MaterialExpressionAdd, 265, 120, const_b=0.0)
        assert EDITOR.connect_material_expressions(finish, "ReflectedLight", reflection, "A")
    if ceiling_reflection:
        eye = expression(unreal.MaterialExpressionCameraPositionWS, -860, 340)
        reflection = custom(
            ceiling_reflection, {"Position": location, "Eye": eye, "Normal": normal, "Roughness": rough},
            result_type.CMOT_FLOAT3, 265, 120,
        )

    if column:
        base = custom("""
            float side = saturate(dot(Normal.xy, normalize(float2(-0.15, 0.95))) * 0.5 + 0.5);
            float floorZ = floor(Center.z / 320.0) * 320.0;
            float foot = smoothstep(2.0, 61.0, Position.z - floorZ);
            float rim = smoothstep(242.0, 316.0, Position.z - floorZ);
            float formLight = lerp(0.72, 1.07, side);
            return Stone * formLight * lerp(0.67, 1.0, foot) * (1.0 - 0.17 * rim);
        """, {"Position": location, "Normal": normal, "Stone": base, "Center":
              expression(unreal.MaterialExpressionObjectPositionWS, -850, 300)}, result_type.CMOT_FLOAT3, -130, 0)

    if reflectivity:
        eye = expression(unreal.MaterialExpressionCameraPositionWS, -860, 340)
        metal_glint = custom("""
            float3 ray = reflect(normalize(Position - Eye), Normal);
            float opening = smoothstep(0.02, 0.37, ray.z);
            float edge = 1.0 - saturate(dot(Normal, normalize(Eye - Position)));
            float atrium = step(676.0, Position.y);
            float floorZ = floor((Position.z + 7.0) / 320.0) * 320.0;
            float ceilingZ = lerp(lerp(266.0, 625.0, step(150.0, Position.z)), floorZ + 276.0, atrium);
            float2 hit = Position.xy + ray.xy * ((ceilingZ - Position.z) / max(0.16, ray.z));
            float2 fold = abs(frac((hit + float2(340.0, 360.0)) / float2(360.0, 720.0) + 0.5) - 0.5);
            float2 first = lerp(float2(abs(hit.x - 804.0), min(abs(hit.y + 100.0), abs(hit.y - 145.0))),
                                fold * float2(360.0, 720.0), step(150.0, Position.z));
            float2 profile = first / float2(67.0, 49.0);
            float west = max(abs(hit.x - 610.0) / 67.0,
                             min(abs(hit.y - 1060.0), abs(hit.y - 1700.0)) / 49.0);
            float east = max(abs(hit.x - 1520.0) / 67.0,
                             min(abs(hit.y - 1110.0), abs(hit.y - 1720.0)) / 49.0);
            float balcony = min(west, east);
            float lampShape = lerp(dot(profile, profile), balcony * balcony, atrium);
        """ + COURT_LIGHT_PROFILE + """
            float courtSpread = courtProfile / 77.0;
            float longAtrium = smoothstep(2110.0, 2260.0, Position.y);
            float lamp = exp(-lerp(lampShape, courtSpread * courtSpread, longAtrium)) * opening;
            float broad = (0.05 + 0.18 * opening) * (0.35 + edge * 0.65);
            return broad * float3(0.48, 0.53, 0.55) + lamp * float3(1.0, 0.89, 0.74);
        """, {"Position": location, "Normal": normal, "Eye": eye}, result_type.CMOT_FLOAT3, -100, 480)
        reflection = multiply(metal_glint, color((reflectivity,) * 3, 10, 610), 265, 480)

    prop = unreal.MaterialProperty
    fill = base
    if not unlit:
        connect(base, prop.MP_BASE_COLOR)
        metal = expression(unreal.MaterialExpressionConstant, -380, 360, r=metallic)
        fill = expression(unreal.MaterialExpressionMultiply, -130, 140, const_b=ambient)
        assert EDITOR.connect_material_expressions(base, "", fill, "A")
        connect(rough, prop.MP_ROUGHNESS)
        connect(metal, prop.MP_METALLIC)
        if normal_texture:
            detail = sample_2d(
                normal_texture, coordinates, -490, 640, unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL,
            )
            frame = {
                "floor": """
                    float3 t = float3(1,0,0);
                    float3 b = float3(0,1,0);
                    if (g.z < 0.7) return g;
                """,
                "walls": """
                    if (abs(g.z) > 0.7) return g;
                    float3 t = normalize(float3(-g.y,g.x,0));
                    float3 b = float3(0,0,-1);
                """,
                "cylinder": """
                    if (abs(g.z) > 0.7) return g;
                    float3 t = normalize(float3(-g.y,g.x,0));
                    float3 b = float3(0,0,-1);
                """,
                "metal": """
                    float3 t = (abs(g.z) > 0.69) ? float3(1,0,0) : normalize(float3(-g.y,g.x,0));
                    t = normalize(t - g * dot(t,g));
                    float3 b = cross(g,t);
                """,
            }[projection]
            perturbation = ("float3 g = normalize(Geo);\n" + frame
                            + f"return normalize(g * max(0.65, Detail.z) + (t * Detail.x + b * Detail.y) * {bump:.4f});")
            world_normal = custom(perturbation, {"Geo": geometric, "Detail": detail}, result_type.CMOT_FLOAT3, 0, 665)
            connect(world_normal, prop.MP_NORMAL)
    if environment and reflectivity:
        mirror = expression(unreal.MaterialExpressionReflectionVectorWS, -600, 860)
        direction = mirror
        if isinstance(environment, unreal.Texture2D):
            direction = custom("""
                float3 d = normalize(Ray);
                return float2(frac(0.5 + atan2(d.y, d.x) / 6.2831853),
                              acos(clamp(d.z, -1.0, 1.0)) / 3.14159265);
            """, {"Ray": mirror}, result_type.CMOT_FLOAT2, -500, 1010)
        cube_sample = expression(
            unreal.MaterialExpressionTextureSample, -335, 860, texture=environment,
            sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR,
        )
        assert EDITOR.connect_material_expressions(direction, "", cube_sample, "UVs")
        cube_color = custom(
            f"return (max(0.0, Radiance) / (1.0 + max(0.0, Radiance))) * {reflectivity * 0.30:.5f};",
            {"Radiance": cube_sample}, result_type.CMOT_FLOAT3, 20, 825,
        )
        if reflection:
            combined = expression(unreal.MaterialExpressionAdd, 490, 520)
            assert EDITOR.connect_material_expressions(reflection, "", combined, "A")
            assert EDITOR.connect_material_expressions(cube_color, "", combined, "B")
            reflection = combined
        else:
            reflection = cube_color
    if reflection:
        emitted = expression(unreal.MaterialExpressionAdd, 490, 180)
        assert EDITOR.connect_material_expressions(fill, "", emitted, "A")
        assert EDITOR.connect_material_expressions(reflection, "", emitted, "B")
        fill = emitted
    connect(fill, prop.MP_EMISSIVE_COLOR)
    if opacity is not None:
        material.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
        material.set_editor_property("two_sided", True)
        edges = expression(
            unreal.MaterialExpressionFresnel, -440, 520,
            exponent=2.6, base_reflect_fraction=0.045
        )
        intensity = expression(unreal.MaterialExpressionMultiply, -140, 520, const_b=edge_opacity)
        tint = expression(unreal.MaterialExpressionAdd, 20, 520, const_b=opacity)
        assert EDITOR.connect_material_expressions(edges, "", intensity, "A")
        assert EDITOR.connect_material_expressions(intensity, "", tint, "A")
        connect(tint, prop.MP_OPACITY)
    assert ASSETS.save_loaded_asset(material), f"Matériau impossible à enregistrer : {path}"
    return material


def textile_pattern(rgb):
    return """
        float3 local = Position - Center;
        float tangent = abs(Normal.x) > abs(Normal.y) ? local.y : local.x;
        float2 weave = float2(tangent * 2.45, local.z * 2.15);
        float2 contrast = 1.0 - smoothstep(0.20, 0.51, fwidth(weave));
        float2 yarn = cos(weave * 6.283185) * contrast;
        float weaveDetail = 1.0 + 0.045 * (yarn.x + yarn.y) + 0.062 * yarn.x * yarn.y;
        float yarnColor = 0.985 + 0.015 * sin(local.z * 4.0 + local.x * 2.1);
        return """ + f"float3({rgb[0]:.5f}, {rgb[1]:.5f}, {rgb[2]:.5f}) * weaveDetail * yarnColor;"


def mall_surfaces():
    limestone = scanned_material("marble_01", "CalcaireFinition", "marble_01_diff_2k.jpg",
                                 "marble_01_nor_dx_2k.jpg", "marble_01_rough_2k.jpg", 2048)
    paving = scanned_material("square_floor_patern_01", "PavesParvis", "square_floor_patern_01_diff_2k.jpg",
                              "square_floor_patern_01_nor_dx_2k.jpg", "square_floor_patern_01_rough_2k.jpg")
    plaster = scanned_material("beige_wall_001", "Enduit", "BaseColor.jpg", "NormalDX.png", "Roughness.png", 2048)
    steel = scanned_material("Metal011", "Inox", "Metal011_1K-PNG_Color.png",
                             "Metal011_1K-PNG_NormalDX.png", "Metal011_1K-PNG_Roughness.png")
    light_probe = import_texture("T_RefletsInterieurs", Path("PBR/subway_entrance/Subway_Entrance.hdr"),
                                 resolution=512)
    leaves = import_texture(
        "T_FoliageScan", Path("Models/PottedPlant/textures/potted_plant_01_leaves_diff_1k.jpg"),
    )
    surface = make_surface
    return {
        "stone": surface(
            "M_Stone", None, 0.31, ambient=0.28, **limestone,
            pattern=LIMESTONE_UVS, polished_floor="first_flight",
            texture_gain=(1.03, 1.04, 1.08), projection="floor", bump=0.25,
        ),
        "gallery_floor": surface(
            "M_SolAtrium", None, 0.33, ambient=0.29, **limestone,
            pattern=LIMESTONE_UVS, polished_floor="atrium",
            texture_gain=(0.99, 1.02, 1.06), projection="floor", bump=0.20,
        ),
        "service_floor": surface(
            "M_SolSas", None, 0.62, ambient=0.29, **limestone,
            pattern="""
                float2 tile = (Position.xy - Center.xy) / 74.0;
                float2 mirrored = abs(2.0 * frac(tile + 0.5) - 1.0);
                return float2(0.366, 0.022) + mirrored * float2(0.246, 0.165);
            """,
            texture_gain=(0.83, 0.85, 0.86), projection="floor", bump=0.19,
        ),
        "service_wall": surface(
            "M_EnduitSas", None, 0.82, ambient=0.26, **plaster,
            pattern="""
                float3 local = Position - Center;
                float majorAxis = abs(Normal.x) > abs(Normal.y) ? local.y : local.x;
                return abs(abs(Normal.z) > 0.7 ? local.xy : float2(majorAxis, -local.z)) / 230.0;
            """,
            texture_gain=(0.90, 0.90, 0.86), projection="walls", bump=0.28,
        ),
        "exterior_floor": surface(
            "M_PavesParvis", None, 0.67, ambient=0.23, **paving,
            pattern="return Position.xy / 370.0;", projection="floor", bump=0.26,
            texture_gain=(0.64, 0.77, 0.92),
        ),
        "entry_mat": surface(
            "M_TapisSortie", None, 0.93, ambient=0.27,
            pattern="""
                float2 weave = Position.xy / float2(1.15, 2.1);
                float2 resolved = 1.0 - smoothstep(0.19, 0.53, fwidth(weave));
                float thread = cos(weave.x * 6.283185) * resolved.x;
                float crossThread = cos(weave.y * 6.283185) * resolved.y;
                float wear = 0.97 + 0.03 * sin(Position.x * 0.035 + Position.y * 0.012);
                return float3(0.047, 0.040, 0.035) * wear * (1.0 + 0.17 * thread + 0.10 * crossThread);
            """,
        ),
        "outside_wall": surface(
            "M_FacadeParvis", None, 0.84, ambient=0.36, **plaster,
            pattern="""
                float span = abs(Normal.x) > abs(Normal.y) ? Position.y : Position.x;
                return float2(span, -Position.z) / 410.0;
            """,
            texture_gain=(0.24, 0.35, 0.57), bump=0.27,
        ),
        "outside_window": surface("M_FenetreNocturne", (0.32, 0.20, 0.091), 0.66, unlit=True),
        "outside_sky": surface(
            "M_CielNuitSortie", None, 1.0, unlit=True,
            pattern="""
                float h = saturate(0.42 + (Position.z - Center.z) / 490.0);
                return lerp(float3(0.020, 0.038, 0.065), float3(0.006, 0.014, 0.030), h);
            """,
        ),
        "water": surface(
            "M_EauAtrium", (0.023, 0.085, 0.082), 0.19, ambient=0.53, reflectivity=0.31,
            environment=light_probe,
        ),
        "atrium_basin": surface(
            "M_MargelleAtrium", None, 0.48, ambient=0.41, **limestone,
            pattern="""
                float around = atan2(Normal.y, Normal.x);
                float2 stoneUV = abs(Normal.z) > 0.68 ? Position.xy / 131.0
                        : float2(3.0 * around, Position.z / 94.0);
                float2 mirror = abs(2.0 * frac(stoneUV * 0.5 + 0.5) - 1.0);
                return float2(0.366, 0.022) + mirror * float2(0.246, 0.165);
            """,
            texture_gain=(0.98, 0.82, 0.63), projection="cylinder", bump=0.14,
        ),
        "atrium_water": surface(
            "M_EauEclaireeAtrium", None, 0.28, unlit=True, reflectivity=0.13, environment=light_probe,
            animated_pattern=True,
            pattern="""
                float2 offset = Position.xy - Center.xy;
                float radius = length(offset);
                float phase = radius * 0.19 - Time * 4.25 + 0.68 * sin(offset.y * 0.031 + Time * 0.81);
                float fine = radius * 0.283 - Time * 5.83 + offset.x * 0.022;
                float resolved = 1.0 - smoothstep(0.50, 2.10, fwidth(phase));
                float fineResolved = 1.0 - smoothstep(0.38, 1.63, fwidth(fine));
                float envelope = smoothstep(7.0, 33.0, radius) * (1.0 - smoothstep(160.0, 206.0, radius));
                float ripple = (0.68 * cos(phase) * resolved + 0.32 * cos(fine) * fineResolved) * envelope;
                float rim = smoothstep(146.0, 206.0, radius);
                float foot = 1.0 - smoothstep(15.0, 144.0, length(offset - float2(-20.0, 11.0)));
                float warm = foot * (0.86 + 0.14 * ripple);
                float3 pool = lerp(float3(0.039, 0.057, 0.052), float3(0.027, 0.045, 0.043), rim);
                return pool + float3(0.126, 0.081, 0.037) * warm
                       + float3(0.013, 0.017, 0.015) * ripple;
            """,
        ),
        "atrium_jet": surface(
            "M_JetEclaireAtrium", None, 0.30, unlit=True, animated_pattern=True,
            pattern="""
                float radius = length(Position.xy - float2(1100.0, 3800.0));
                float rise = Position.z + 2240.0;
                float travel = lerp(rise, radius * 1.17, smoothstep(5.0, 16.0, radius));
                float phase = travel * 0.146 - Time * 9.2;
                float resolved = 1.0 - smoothstep(0.42, 1.98, fwidth(phase));
                float wave = 0.5 + 0.5 * cos(phase);
                float glint = wave * wave * resolved * 0.15;
                float facing = saturate(dot(Normal, float3(-0.49, -0.31, 0.81)) * 0.5 + 0.5);
                return lerp(float3(0.23, 0.21, 0.17), float3(0.55, 0.48, 0.33), facing)
                       + glint * float3(0.94, 0.78, 0.52);
            """,
        ),
        "atrium_wall": surface(
            "M_EnduitGrandAtrium", None, 0.77, ambient=0.25, **plaster,
            pattern="""
                float span = abs(Normal.x) > abs(Normal.y) ? Position.y : Position.x;
                return float2(span, -Position.z) / 283.0;
            """,
            texture_gain=(0.96, 0.93, 0.87), bump=0.30, tone=COURT_WALL_TONE,
        ),
        "atrium_fascia": surface(
            "M_ChantGrandAtrium", None, 0.69, ambient=0.27, **plaster,
            pattern="""
                float span = abs(Normal.x) > abs(Normal.y) ? Position.y : Position.x;
                return float2(span, -Position.z) / 235.0;
            """,
            texture_gain=(0.98, 0.96, 0.91), bump=0.27, tone=COURT_FASCIA_TONE,
        ),
        "wall": surface(
            "M_Wall", None, 0.78, ambient=0.28, **plaster,
            pattern="""
                float span = abs(Normal.x) > abs(Normal.y) ? Position.y : Position.x;
                return float2(span, -Position.z) / 300.0;
            """,
            texture_gain=(0.96, 0.93, 0.87), bump=0.43,
        ),
        "column": surface(
            "M_Pilier", None, 0.73, ambient=0.36, **plaster, column=True,
            pattern="""
                float around = atan2(-Normal.y, -Normal.x) * (0.50 / 3.14159265);
                return float2(around, -Position.z / 300.0);
            """,
            texture_gain=(1.04, 1.01, 0.95), projection="cylinder", bump=0.37,
        ),
        "ceiling": surface(
            "M_Ceiling", None, 0.89, ambient=0.39,
            pattern="""
                float2 edge = abs(frac(Position.xy / 62.0) - 0.5);
                float mask = smoothstep(0.487, 0.499, max(edge.x, edge.y));
                float tile = sin(dot(floor(Position.xy / 62.0), float2(0.75, 1.15)));
                float grain = sin(Position.x * 2.45 + Position.y * 0.71) *
                              sin(Position.y * 3.0 - Position.x * 0.40);
                return float3(0.329, 0.289, 0.240) *
                       (0.98 + tile * 0.038 + grain * 0.016 - mask * 0.55);
            """,
        ),
        "trim": surface("M_Trim", (0.012, 0.029, 0.028), 0.43, ambient=0.47),
        "steel": surface(
            "M_Steel", None, 0.39, 0.72, ambient=0.16, reflectivity=0.54, **steel,
            environment=light_probe, projection="metal", bump=0.16,
            pattern="""
                if (abs(Normal.z) > 0.69)
                    return Position.xy / float2(90.0, 205.0);
                float span = abs(Normal.x) > abs(Normal.y) ? Position.y : Position.x;
                return float2(span / 92.0, -Position.z / 210.0);
            """,
            texture_gain=(0.55, 0.56, 0.55),
        ),
        "frame": surface("M_Frame", (0.055, 0.048, 0.041), 0.46, 0.29, ambient=0.30),
        "steps": surface(
            "M_Steps", None, 0.43, 0.49, ambient=0.28, reflectivity=0.21, instanced=True,
            pattern="""
                float face = lerp(0.62, 1.0, saturate(Normal.z));
                float brush = 0.98 + 0.02 * sin(Position.x * 2.13);
                return float3(0.176, 0.164, 0.148) * face * brush;
            """,
        ),
        "rubber": surface("M_Rubber", (0.016, 0.015, 0.014), 0.27, ambient=0.21, reflectivity=0.26,
                          environment=light_probe),
        "moving_handrail": surface(
            "M_MovingHandrail", None, 0.28, ambient=0.23, reflectivity=0.23, environment=light_probe,
            animated_pattern=True, pattern_uses_uv=True,
            pattern="""
                // UV.x measures metres along the guide, including the rounded landings.
                float travel = UV.x - 0.50 * Time;
                float lap = frac(travel / 1.64 + 0.11);
                float distanceToJoint = abs(lap - 0.53) * 1.64;
                float antialias = 0.65 * fwidth(travel);
                float joint = 1.0 - smoothstep(0.006, 0.016 + antialias, distanceToJoint);
                float wear = 1.0 - smoothstep(0.029, 0.091 + antialias, abs(distanceToJoint - 0.121));
                float grain = sin(travel * 41.0 + 1.35 * sin(UV.y * 37.6991118));
                float resolution = 1.0 - smoothstep(0.042, 0.13, antialias);
                float tone = 0.94 + resolution * (0.055 * grain + 0.37 * wear - 0.36 * joint);
                return float3(0.018, 0.017, 0.015) * tone;
            """,
        ),
        "yellow": surface("M_TreadEdge", (0.43, 0.26, 0.045), 0.54, ambient=0.36, instanced=True),
        "white": surface("M_Light", (1.35, 1.22, 1.03), 0.2, unlit=True),
        "marker": surface("M_StepLight", (1.53, 1.12, 0.66), 0.20, unlit=True),
        "glass": surface("M_Glass", (0.095, 0.124, 0.116), 0.26, unlit=True, opacity=0.021,
                         reflectivity=0.34, environment=light_probe),
        "shop_glass": surface("M_VitrineClaire", (0.078, 0.093, 0.104), 0.23, unlit=True,
                              opacity=0.018, edge_opacity=0.14, reflectivity=0.38, environment=light_probe),
        "showcase_plinth": surface(
            "M_PierrePodiumVitrine", None, 0.65, ambient=0.40, **limestone,
            pattern="""
                float span = abs(Normal.x) > abs(Normal.y) ? Position.y : Position.x;
                float2 uv = abs(Normal.z) > 0.69 ? Position.xy / 78.0 : float2(span, -Position.z) / 92.0;
                float2 mirror = abs(2.0 * frac(uv * 0.5 + 0.5) - 1.0);
                return float2(0.366, 0.022) + mirror * float2(0.246, 0.165);
            """,
            texture_gain=(0.89, 0.88, 0.85), projection="metal", bump=0.17,
        ),
        "shutter": surface(
            "M_Shutter", None, 0.52, 0.32, ambient=0.29, reflectivity=0.14,
            pattern="""
                float phase = Position.z / 4.42;
                float depth = 1.0 - smoothstep(0.16, 0.68, fwidth(phase));
                float crest = 0.12 + 0.08 * sin(phase * 6.283185) * depth;
                float groove = lerp(1.0, 0.55 + 0.45 * smoothstep(0.035, 0.13, frac(phase)), depth);
                float foot = 0.72 + 0.28 * smoothstep(7.0, 81.0, Position.z - floor(Position.z / 320.0) * 320.0);
                return crest * groove * foot * float3(0.86, 0.83, 0.78);
            """,
        ),
        "wood": surface("M_Bench", (0.126, 0.072, 0.040), 0.53, ambient=0.42),
        "leaves": surface("M_LeavesScan", None, 0.68, ambient=0.36, texture=leaves,
                          texture_gain=(0.85, 0.90, 0.82)),
        "mannequin": surface("M_MannequinIvory", (0.49, 0.43, 0.33), 0.41, ambient=0.40),
        "cream": surface("M_MannequinCreamFabric", None, 0.76, ambient=0.38,
                         pattern=textile_pattern((0.58, 0.48, 0.34))),
        "charcoal": surface("M_MannequinCharcoalFabric", None, 0.75, ambient=0.40,
                            pattern=textile_pattern((0.031, 0.027, 0.022))),
        "shirt": surface("M_MannequinShirt", None, 0.76, ambient=0.38,
                         pattern=textile_pattern((0.61, 0.60, 0.57))),
        "trousers": surface("M_MannequinTrousers", None, 0.76, ambient=0.38,
                            pattern=textile_pattern((0.38, 0.31, 0.22))),
        "plinth": surface("M_MannequinPlinth", (0.48, 0.39, 0.28), 0.84, ambient=0.32),
    }
