"""Import and place the two original spatial loops for the Windows Lot 1 scene."""

from pathlib import Path

import unreal


AUDIO_SOURCE = Path(__file__).resolve().parents[1] / "SourceArt" / "Audio" / "Production"
AUDIO_CONTENT = "/Game/Mall8/Production/Audio"


def import_loops(names):
    tasks = []
    for name in names:
        filename = AUDIO_SOURCE / (name + ".wav")
        if not filename.is_file():
            raise FileNotFoundError(f"Original Mall8 audio is missing: {filename}")
        task = unreal.AssetImportTask()
        task.set_editor_property("filename", str(filename))
        task.set_editor_property("destination_path", AUDIO_CONTENT)
        task.set_editor_property("automated", True)
        task.set_editor_property("replace_existing", True)
        task.set_editor_property("save", False)
        tasks.append(task)

    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
    assets = unreal.get_editor_subsystem(unreal.EditorAssetSubsystem)
    result = {}
    for task, name in zip(tasks, names):
        wave = assets.load_asset(f"{AUDIO_CONTENT}/{name}")
        imported = task.get_editor_property("imported_object_paths")
        if not imported or not isinstance(wave, unreal.SoundWave):
            raise RuntimeError(f"Unreal did not import the source wave {name}.")
        wave.set_editor_property("looping", True)
        wave.set_editor_property("virtualization_mode", unreal.VirtualizationMode.PLAY_WHEN_SILENT)
        wave.set_sound_asset_compression_type(unreal.SoundAssetCompressionType.PCM)
        if not assets.save_loaded_asset(wave):
            raise RuntimeError(f"Unreal did not save the source wave {name}.")
        result[name] = wave
    return result


def spatial_attenuation(inner_radius, falloff, *, occlusion):
    settings = unreal.SoundAttenuationSettings()
    settings.set_editor_property("attenuate", True)
    settings.set_editor_property("spatialize", True)
    settings.set_editor_property("attenuation_shape_extents", unreal.Vector(inner_radius, 0, 0))
    settings.set_editor_property("falloff_distance", falloff)
    settings.set_editor_property("enable_occlusion", occlusion)
    if occlusion:
        settings.set_editor_property("occlusion_low_pass_filter_frequency", 1900.0)
        settings.set_editor_property("occlusion_volume_attenuation", 0.68)
        settings.set_editor_property("occlusion_interpolation_time", 0.28)
    return settings


def install_lot1_audio(spawn, *, motor_position, vent_position):
    """Use the Lot 1 generator's actor factory. Positions are Unreal centimetres."""
    sources = (
        ("Escalator_Moteur_Loop", "Son moteur sous le palier", motor_position, 115.0, 1500.0, 0.57, True),
        ("Ventilation_Plafond_Loop", "Son bouche de ventilation", vent_position, 120.0, 850.0, 0.40, False),
    )
    waves = import_loops(tuple(source[0] for source in sources))
    actors = []
    for name, label, position, radius, falloff, gain, occlusion in sources:
        sound = waves[name]
        actor = spawn(unreal.AmbientSound, label, position)
        component = actor.get_editor_property("audio_component")
        component.set_sound(sound)
        component.set_editor_property("allow_spatialization", True)
        component.set_editor_property("override_attenuation", True)
        component.set_editor_property("attenuation_overrides", spatial_attenuation(radius, falloff, occlusion=occlusion))
        component.set_editor_property("volume_multiplier", gain)
        component.set_editor_property("auto_activate", True)
        unreal.log(f"MALL8_LOT1_AUDIO wave={name} position={position} inner_cm={radius} falloff_cm={falloff}")
        actors.append(actor)
    return tuple(actors)
