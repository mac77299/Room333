import pygame
import random
import sys
import math
import array
import os

# ==============================================================================
# 1. ENGINE INITIALIZATION & PYGAME SETUP
# ==============================================================================
pygame.init()
try:
    # 22050Hz, 16-bit, mono channel for mathematical sound synthesis
    pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
except Exception as e:
    print(f"오디오 믹서 초기화 실패: {e} (사운드 없이 진행)")

WIDTH, HEIGHT = 1024, 768
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("👁️ ROOM 333: ANTIGRAVITY HORROR ESCAPE")

clock = pygame.time.Clock()
FPS = 60

# ==============================================================================
# 2. COLOR PALETTE SYSTEM (Aesthetic HSL-tailored Dark/Blood Tones)
# ==============================================================================
COLOR_BG = (10, 8, 14)            # Hazy dark violet-black
COLOR_BLOOD = (150, 10, 20)        # Fresh blood red
COLOR_DARK_BLOOD = (75, 5, 10)     # Dried blood
COLOR_FLASHLIGHT = (255, 252, 230) # Warm bulb cream
COLOR_WHITE = (235, 235, 240)      # Dust pale white
COLOR_GOLD = (212, 165, 45)        # Old brass key
COLOR_IRON = (100, 100, 110)       # Cold rusted iron
COLOR_DARK_GRAY = (35, 35, 38)     # Shadowed outlines
COLOR_NEON_GREEN = (34, 197, 94)   # Electric powered green
COLOR_NEON_RED = (239, 68, 68)     # Warning alert red
COLOR_INV_BG = (18, 16, 22)        # Inventory dash background
COLOR_TEXT_LOG = (180, 175, 195)   # Haunted text violet-grey

# Cross-platform system font list for beautiful Korean text support on Mac/Windows/Linux
KOREAN_FONTS = ['applesdgothicneo', 'applegothic', 'malgungothic', 'nanumgothic', 'nanumbareungothic', 'notosanskr', 'unbatang', 'seoul', 'arial']

# ==============================================================================
# 3. PROCEDURAL SOUND SYNTHESIS CHIPSET (No External Assets Required)
# ==============================================================================
class SoundSynth:
    """Mathematical synthesizer that generates 8-bit atmospheric BGM loops and SFX in real-time."""
    def __init__(self):
        self.sounds = {}
        self.ambient_channel = None
        self.enabled = True
        self._generate_all_sfx()
        self._generate_ambient_bgm()

    def _generate_all_sfx(self):
        sample_rate = 22050

        def create_sfx(freq_func, duration, base_vol=0.2, wave_type='sine'):
            num_samples = int(sample_rate * duration)
            buf = array.array('h', [0] * num_samples)
            phase = 0.0
            
            for i in range(num_samples):
                t = i / sample_rate
                freq = freq_func(t)
                env = 1.0
                
                # ADSR Release decay
                if t > duration - 0.03:
                    env = (duration - t) / 0.03
                
                phase += (2.0 * math.pi * freq) / sample_rate
                
                if wave_type == 'sine':
                    sample = math.sin(phase)
                elif wave_type == 'square':
                    sample = 1.0 if math.sin(phase) >= 0.0 else -1.0
                elif wave_type == 'saw':
                    sample = 2.0 * (phase / (2.0 * math.pi) - math.floor(phase / (2.0 * math.pi) + 0.5))
                elif wave_type == 'noise':
                    sample = random.uniform(-1.0, 1.0)
                else:
                    sample = math.sin(phase)
                    
                val = int(32767 * base_vol * sample * env)
                val = max(-32768, min(32767, val))
                buf[i] = val
                
            try:
                return pygame.mixer.Sound(buffer=buf.tobytes())
            except Exception as e:
                print(f"SFX 생성 에러: {e}")
                return None

        # [SFX 1] Heartbeat - Decaying low sine wave thumps
        self.sounds['heartbeat'] = create_sfx(
            lambda t: 65.0 - 25.0 * (t/0.12) if t < 0.12 or (0.22 <= t < 0.34) else 10.0,
            0.5, 0.75, 'sine'
        )
        # Overwrite the sound values specifically for dual heartbeat structure
        self._remap_heartbeat()

        # [SFX 2] Creepy Whisper - Dissonant pitch sweeping wave mixed with noise
        self.sounds['whisper'] = create_sfx(
            lambda t: 320.0 + 150.0 * math.sin(t * math.pi * 32.0),
            0.75, 0.08, 'noise'
        )

        # [SFX 3] Mechanical Click - Sharp high pitch sine trigger
        self.sounds['click'] = create_sfx(
            lambda t: max(200, 3200 - 3000 * (t / 0.015)),
            0.015, 0.15, 'sine'
        )

        # [SFX 4] Door Creak - Grating sawtooth sweep
        self.sounds['door_creak'] = create_sfx(
            lambda t: 140.0 + 30.0 * t + 15.0 * math.sin(t * math.pi * 14.0),
            1.5, 0.12, 'saw'
        )

        # [SFX 5] Item Pickup - Crystal arpeggio chime
        self.sounds['pickup'] = create_sfx(
            lambda t: 523.25 if t < 0.1 else (659.25 if t < 0.2 else (783.99 if t < 0.3 else 1046.50)),
            0.45, 0.18, 'sine'
        )

        # [SFX 6] Lock Release / Clunk - Heavy low clunk
        self.sounds['unlock'] = create_sfx(
            lambda t: max(40, 180 - 140 * (t / 0.4)),
            0.4, 0.35, 'square'
        )

        # [SFX 7] Pills Consumption - Swallowing sound
        self.sounds['swallow'] = create_sfx(
            lambda t: max(50, 450 - 400 * (t / 0.25)),
            0.25, 0.25, 'noise'
        )

        # [SFX 8] Screamer / Jumpscare Scream - Extreme noise + saw sweep
        self.sounds['jumpscare'] = create_sfx(
            lambda t: 2800.0 - 2400.0 * (t/1.8) + random.uniform(-600.0, 600.0),
            1.8, 0.55, 'saw'
        )
        
        # [SFX 9] Weeping Ghost - sobbing groan
        self.sounds['weeping_ghost'] = create_sfx(
            lambda t: 240.0 - 50.0 * math.sin(t * math.pi / 2.2) + 12.0 * math.sin(t * math.pi * 16.0),
            2.2, 0.15, 'saw'
        )
        self._remap_weeping_ghost()
        
        # [SFX 10] Distant Metallic Screech
        self.sounds['distant_screech'] = create_sfx(
            lambda t: 1500.0 - 800.0 * (t / 1.8) + 150.0 * math.sin(t * math.pi * 56.0),
            1.8, 0.08, 'sine'
        )
        self._remap_distant_screech()

    def _remap_heartbeat(self):
        # Precise re-synthesis of standard double-thump (lub-dub) sound
        sample_rate = 22050
        duration = 0.55
        num_samples = int(sample_rate * duration)
        buf = array.array('h', [0] * num_samples)
        
        for i in range(num_samples):
            t = i / sample_rate
            # First thump
            if 0.0 <= t < 0.12:
                t_loc = t
                env = math.exp(-t_loc * 30.0)
                freq = 75.0 - 45.0 * (t_loc / 0.12)
                sample = math.sin(2.0 * math.pi * freq * t_loc) * env
            # Second thump
            elif 0.18 <= t < 0.30:
                t_loc = t - 0.18
                env = math.exp(-t_loc * 30.0)
                freq = 70.0 - 45.0 * (t_loc / 0.12)
                sample = math.sin(2.0 * math.pi * freq * t_loc) * env
            else:
                sample = 0.0
                
            val = int(32767 * sample * 0.75)
            buf[i] = max(-32768, min(32767, val))
        try:
            self.sounds['heartbeat'] = pygame.mixer.Sound(buffer=buf.tobytes())
        except Exception:
            pass

    def _remap_weeping_ghost(self):
        sample_rate = 22050
        duration = 2.2
        num_samples = int(sample_rate * duration)
        buf = array.array('h', [0] * num_samples)
        phase = 0.0
        for i in range(num_samples):
            t = i / sample_rate
            sob_pulse = abs(math.sin(2.0 * math.pi * 3.5 * t)) * (0.65 + 0.35 * math.sin(2.0 * math.pi * 0.5 * t))
            freq = 230.0 - 45.0 * math.sin(t * math.pi / duration) + 10.0 * math.sin(2.0 * math.pi * 8.0 * t)
            phase += (2.0 * math.pi * freq) / sample_rate
            saw = 2.0 * (phase / (2.0 * math.pi) - math.floor(phase / (2.0 * math.pi) + 0.5))
            sample = (math.sin(phase) * 0.72 + saw * 0.28) * sob_pulse * math.sin(t * math.pi / duration)
            val = int(32767 * sample * 0.18)
            buf[i] = max(-32768, min(32767, val))
        try:
            self.sounds['weeping_ghost'] = pygame.mixer.Sound(buffer=buf.tobytes())
        except Exception:
            pass

    def _remap_distant_screech(self):
        sample_rate = 22050
        duration = 1.8
        num_samples = int(sample_rate * duration)
        buf = array.array('h', [0] * num_samples)
        phase = 0.0
        for i in range(num_samples):
            t = i / sample_rate
            env = math.exp(-t * 2.2)
            freq = 1400.0 - 700.0 * (t / 1.8) + 130.0 * math.sin(2.0 * math.pi * 26.0 * t)
            phase += (2.0 * math.pi * freq) / sample_rate
            echo = 1.0 + 0.4 * math.sin(2.0 * math.pi * 5.0 * t)
            sample = math.sin(phase) * env * echo * (0.65 + 0.35 * random.uniform(-1.0, 1.0))
            val = int(32767 * sample * 0.12)
            buf[i] = max(-32768, min(32767, val))
        try:
            self.sounds['distant_screech'] = pygame.mixer.Sound(buffer=buf.tobytes())
        except Exception:
            pass

    def _generate_ambient_bgm(self):
        # 20-second long, dynamically evolving cinematic horror soundscape.
        # Spanned over 4 evolving stages to eliminate loop fatigue, incorporating
        # programmatic ambient whispers and distant screams inside the waveform.
        sample_rate = 22050
        duration = 20.0
        num_samples = int(sample_rate * duration)
        buf = array.array('h', [0] * num_samples)
        
        # Phases for our sound oscillators
        phase_sub = 0.0
        phase_tri1 = 0.0
        phase_tri2 = 0.0
        
        phases_cluster = [0.0, 0.0, 0.0, 0.0]
        cluster_freqs = [800.0, 807.5, 815.0, 824.2]
        
        phase_ghost = 0.0
        
        for i in range(num_samples):
            t = i / sample_rate
            
            # --- LAYER 1: Deep sub-bass wind (Continuous but slowly swelling) ---
            sub_lfo = math.sin(2.0 * math.pi * 0.05 * t)
            sub_freq = 41.0 + 3.0 * math.sin(2.0 * math.pi * 0.12 * t)
            phase_sub += (2.0 * math.pi * sub_freq) / sample_rate
            sub_sample = 2.0 * (phase_sub / (2.0 * math.pi) - math.floor(phase_sub / (2.0 * math.pi) + 0.5))
            sub_swell = 0.25 + 0.15 * sub_lfo
            
            # --- LAYER 2: Tritone Beating Drone (Swells between 3s and 13s) ---
            tri_swell = 0.0
            if 3.0 <= t < 13.0:
                tri_swell = math.sin((t - 3.0) * math.pi / 10.0)
                
            freq_tri1 = 160.0 + 1.2 * math.sin(2.0 * math.pi * 0.7 * t)
            freq_tri2 = 226.27 + 1.8 * math.sin(2.0 * math.pi * 0.5 * t)
            
            phase_tri1 += (2.0 * math.pi * freq_tri1) / sample_rate
            phase_tri2 += (2.0 * math.pi * freq_tri2) / sample_rate
            
            tri_beating = 0.5 + 0.5 * math.sin(2.0 * math.pi * 0.28 * t)
            tri_sample = (math.sin(phase_tri1) * 0.5 + math.sin(phase_tri2) * 0.5) * tri_beating
            
            # --- LAYER 3: Horror Violins (Frantic Cluster) (Swells between 8s and 18s) ---
            strings_swell = 0.0
            if 8.0 <= t < 18.0:
                strings_swell = math.sin((t - 8.0) * math.pi / 10.0)
                
            vib_lfo = math.sin(2.0 * math.pi * 18.0 * t)
            cluster_sample = 0.0
            for idx, base_f in enumerate(cluster_freqs):
                mod_f = base_f + 9.0 * vib_lfo * (1.0 + 0.15 * idx)
                phases_cluster[idx] += (2.0 * math.pi * mod_f) / sample_rate
                cluster_sample += math.sin(phases_cluster[idx]) * 0.25
                
            # --- LAYER 4: Embedded Spooky Ghost Sounds ---
            ghost_sample = 0.0
            if 6.0 <= t < 8.5:
                gt = t - 6.0
                g_freq = 220.0 - 40.0 * math.sin(gt * math.pi / 2.5) + 8.0 * math.sin(2.0 * math.pi * 7.0 * gt)
                phase_ghost += (2.0 * math.pi * g_freq) / sample_rate
                ghost_sample += math.sin(phase_ghost) * math.sin(gt * math.pi / 2.5) * 0.15
            elif 16.5 <= t < 18.5:
                gt = t - 16.5
                g_freq = 1200.0 - 600.0 * gt + 80.0 * math.sin(2.0 * math.pi * 22.0 * gt)
                phase_ghost += (2.0 * math.pi * g_freq) / sample_rate
                ghost_sample += math.sin(phase_ghost) * math.exp(-gt * 2.0) * 0.08
                
            # --- LAYER 5: Soft wall clicks & insects ---
            click_impulse = 0.0
            click_trigger = math.sin(2.0 * math.pi * 3.5 * t) * math.cos(2.0 * math.pi * 0.6 * t)
            if click_trigger > 0.93:
                click_impulse = random.uniform(-1.0, 1.0) * 0.25
                
            # MASTER MIX
            mix = (sub_sample * sub_swell * 0.35) + \
                  (tri_sample * tri_swell * 0.30) + \
                  (cluster_sample * strings_swell * 0.24) + \
                  ghost_sample + click_impulse
                  
            static_wash = random.uniform(-1.0, 1.0) * 0.025
            
            val = int(32767 * (mix + static_wash) * 0.22)
            buf[i] = max(-32768, min(32767, val))
            
        try:
            self.bgm = pygame.mixer.Sound(buffer=buf.tobytes())
        except Exception as e:
            print(f"BGM 생성 에러: {e}")
            self.bgm = None


    def play(self, name):
        if self.enabled and name in self.sounds and self.sounds[name]:
            self.sounds[name].play()

    def start_bgm(self):
        if self.enabled and self.bgm:
            try:
                # Play continuously on Channel 0
                self.ambient_channel = pygame.mixer.Channel(0)
                self.ambient_channel.play(self.bgm, loops=-1)
                self.ambient_channel.set_volume(0.65)
            except Exception:
                pass

    def stop_bgm(self):
        if self.ambient_channel:
            self.ambient_channel.stop()

synth = SoundSynth()

# ==============================================================================
# 4. PARTICLE EFFECTS SYSTEM (Dust Motes, Splattering Blood Drips, Electric Sparks)
# ==============================================================================
class Particle:
    def __init__(self, x, y, vx, vy, color, radius, duration, part_type='dust'):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.radius = radius
        self.max_duration = duration
        self.timer = duration
        self.type = part_type

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.timer -= 1
        
        if self.type == 'blood':
            self.vy += 0.12  # Gravity
        elif self.type == 'spark':
            self.vy += 0.08
            self.radius = max(0.1, self.radius - 0.05)
        elif self.type == 'dust':
            self.vx += math.sin(self.timer * 0.05) * 0.02

    def draw(self, surf):
        ratio = max(0.0, self.timer / self.max_duration)
        alpha = int(255 * ratio)
        if alpha <= 0 or self.radius <= 0: return

        p_surf = pygame.Surface((int(self.radius * 4), int(self.radius * 4)), pygame.SRCALPHA)
        center = int(self.radius * 2)
        r_col = (*self.color, alpha)

        if self.type == 'blood' or self.type == 'dust':
            pygame.draw.circle(p_surf, r_col, (center, center), int(self.radius))
        elif self.type == 'spark':
            pygame.draw.line(p_surf, r_col, (center - int(self.radius), center), (center + int(self.radius), center), 2)
            pygame.draw.line(p_surf, r_col, (center, center - int(self.radius)), (center, center + int(self.radius)), 2)

        surf.blit(p_surf, (int(self.x - center), int(self.y - center)))

class ScreenShake:
    def __init__(self):
        self.intensity = 0
        self.decay = 0.90

    def trigger(self, amount):
        self.intensity = amount

    def update(self):
        if self.intensity > 0.1:
            self.intensity *= self.decay
        else:
            self.intensity = 0

    def get_offset(self):
        if self.intensity > 0:
            return int(random.uniform(-self.intensity, self.intensity)), int(random.uniform(-self.intensity, self.intensity))
        return 0, 0

# ==============================================================================
# 5. SANITY SYSTEM & PHANTOM SHADOW SPECTRES
# ==============================================================================
class PhantomShadow:
    """Phantom red-eyed silhouettes that spawn in the shadows, staring at the player."""
    def __init__(self):
        self.x = random.randint(100, WIDTH - 100)
        self.y = random.randint(100, HEIGHT - 220)
        self.eye_gap = random.randint(16, 26)
        self.vibe_offset = random.uniform(0, 2*math.pi)
        self.scale = 0.0
        self.fading_out = False
        self.alpha = 0
        self.stared_timer = 0

    def update(self, fx, fy, f_radius, dt):
        dx = self.x - fx
        dy = self.y - fy
        dist = math.hypot(dx, dy)
        
        self.vibe_offset += 0.08
        
        # If flashlight hits the shadow, it begins fading out
        if dist < f_radius:
            self.fading_out = True
            
        if self.fading_out:
            self.alpha = max(0, self.alpha - 15)
        else:
            self.alpha = min(220, self.alpha + 5)
            
        return self.alpha <= 0

    def draw(self, surf):
        if self.alpha <= 0: return
        
        # Staring eye vibrations
        vibe_y = int(math.sin(self.vibe_offset) * 2.5)
        
        shadow_surf = pygame.Surface((120, 60), pygame.SRCALPHA)
        # Programmatic spooky eyes with soft glowing sockets
        color_glow = (180, 0, 0, int(self.alpha * 0.25))
        color_core = (255, 10, 10, self.alpha)
        
        # Left Eye
        lx, ly = 60 - self.eye_gap // 2, 30 + vibe_y
        pygame.draw.circle(shadow_surf, color_glow, (lx, ly), 14)
        pygame.draw.ellipse(shadow_surf, color_core, (lx - 6, ly - 3, 12, 6))
        pygame.draw.circle(shadow_surf, COLOR_WHITE, (lx, ly), 1.5)
        
        # Right Eye
        rx, ry = 60 + self.eye_gap // 2, 30 + vibe_y
        pygame.draw.circle(shadow_surf, color_glow, (rx, ry), 14)
        pygame.draw.ellipse(shadow_surf, color_core, (rx - 6, ry - 3, 12, 6))
        pygame.draw.circle(shadow_surf, COLOR_WHITE, (rx, ry), 1.5)
        
        surf.blit(shadow_surf, (self.x - 60, self.y - 30))

class SanitySystem:
    def __init__(self):
        self.sanity = 100.0
        self.shadows = []
        self.spawn_timer = 300 # spawn checking interval
        self.heartbeat_timer = 0.0

    def update(self, fx, fy, f_radius, is_dark, dt):
        # Drains slowly in darkness, rapidly when shadows exist
        drain_rate = 0.02
        if is_dark:
            drain_rate = 0.05
        
        # Drains faster if shadows stare at player
        active_shadows = len(self.shadows)
        drain_rate += active_shadows * 0.12
        
        self.sanity = max(0.0, self.sanity - drain_rate)
        
        # Check and spawn shadows
        if self.sanity < 60.0:
            self.spawn_timer -= 1
            if self.spawn_timer <= 0:
                self.spawn_timer = random.randint(180, 360)
                if len(self.shadows) < 3:
                    self.shadows.append(PhantomShadow())
                    
        # Update shadows
        for s in self.shadows[:]:
            died = s.update(fx, fy, f_radius, dt)
            if died:
                self.shadows.remove(s)
                synth.play('whisper')

        # Control Heartbeat frequency based on panic level
        self.heartbeat_timer -= 0.016
        if self.heartbeat_timer <= 0:
            synth.play('heartbeat')
            # Speed increases as sanity drops (1.3s delay at 100%, 0.38s delay at 0%)
            self.heartbeat_timer = 0.38 + 0.92 * (self.sanity / 100.0)
            return True
        return False

    def draw_shadows(self, surf):
        for s in self.shadows:
            s.draw(surf)

# ==============================================================================
# 6. FLASHLIGHT ATMOSPHERIC SYSTEM
# ==============================================================================
class Flashlight:
    def __init__(self):
        self.x = WIDTH // 2
        self.y = HEIGHT // 2
        self.target_radius = 165
        self.radius = 165
        self.flicker_timer = 0
        self.flicker_intensity = 1.0
        self.is_dead = False
        self.dead_timer = 0

    def update(self, mx, my, sanity):
        # Smooth movement lag
        self.x += (mx - self.x) * 0.15
        self.y += (my - self.y) * 0.15
        
        # Reduce flashlight radius slightly at low sanity
        self.target_radius = 165 - (100.0 - sanity) * 0.55
        self.radius += (self.target_radius - self.radius) * 0.05
        
        if self.is_dead:
            self.dead_timer -= 1
            if self.dead_timer <= 0:
                self.is_dead = False
                
        # Random flickers
        if not self.is_dead:
            self.flicker_timer -= 1
            if self.flicker_timer <= 0:
                # Trigger rate depends heavily on sanity
                trigger_chance = 0.02 + (100.0 - sanity) * 0.003
                if random.uniform(0, 1) < trigger_chance:
                    self.flicker_timer = random.randint(4, 18)
                    self.flicker_intensity = random.uniform(0.1, 0.45)
                    # Chance of small sparks when flickering
                    return True
                else:
                    self.flicker_intensity = 1.0
        return False

    def kill_flashlight(self, frames):
        self.is_dead = True
        self.dead_timer = frames
        self.flicker_intensity = 0.0

    def draw(self, surf):
        # Create dark screen overlay
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((8, 6, 12, 246)) # Deep scary violet-black
        
        if not self.is_dead and self.flicker_intensity > 0.0:
            cx, cy = int(self.x), int(self.y)
            r = int(self.radius * self.flicker_intensity)
            
            # Render multi-layered glowing radial transparency
            for step in range(5):
                alpha = int(246 * (1.0 - (step / 5.0)))
                rad = int(r * (1.2 - (step * 0.15)))
                
                # Spot surface with alpha masking
                spot = pygame.Surface((rad*2, rad*2), pygame.SRCALPHA)
                pygame.draw.circle(spot, (0, 0, 0, alpha), (rad, rad), rad)
                
                # Blend using subtractive alpha logic
                overlay.blit(spot, (cx - rad, cy - rad), special_flags=pygame.BLEND_RGBA_SUB)
                
            # Faint inner bulb highlight circle
            inner_glow = pygame.Surface((r*2, r*2), pygame.SRCALPHA)
            pygame.draw.circle(inner_glow, (255, 252, 230, int(20 * self.flicker_intensity)), (r, r), r)
            overlay.blit(inner_glow, (cx - r, cy - r), special_flags=pygame.BLEND_RGBA_ADD)
            
        surf.blit(overlay, (0, 0))

# ==============================================================================
# 7. INTERACTIVE POINT-AND-CLICK OBJECTS & SCENE ENGINE
# ==============================================================================
class InteractiveObject:
    def __init__(self, name, rect, description, target_state=None, required_item=None):
        self.name = name
        self.rect = pygame.Rect(rect)
        self.description = description
        self.target_state = target_state
        self.required_item = required_item
        self.is_open = False
        self.is_unlocked = False

    def is_hovered(self, fx, fy, f_radius, mx, my):
        # Must be in flashlight beam to see/hover
        dist = math.hypot(mx - fx, my - fy)
        if dist < f_radius:
            return self.rect.collidepoint(mx, my)
        return False

class RoomScene:
    def __init__(self):
        # Define cellar layout clickable regions
        self.objects = {
            'vault_door': InteractiveObject('쇠창살 거대한 문', (810, 210, 160, 360), '두꺼운 강철 장벽이다. 번호식 보안 키패드가 장착되어 있다.', 'KEYPAD_ZOOM'),
            'mirror': InteractiveObject('피투성이 거울', (200, 150, 140, 180), '유리가 산산조각 나 있다. 붉은 글자가 비쳐 보인다.', 'MIRROR_ZOOM'),
            'cabinet': InteractiveObject('오래된 수납장', (460, 280, 180, 380), '먼지가 가득 쌓인 철제 캐비닛이다.', None),
            'desk': InteractiveObject('나무 책상', (100, 480, 280, 180), '칠이 다 벗겨진 책상이다.', None),
            'drawer': InteractiveObject('책상 서랍', (180, 525, 100, 50), '꼭 잠겨 있다. 열쇠구멍이 보인다.', None, 'Rusty Key'),
            'vent': InteractiveObject('환풍구 그릴', (500, 60, 120, 60), '나사가 단단히 박혀 열 수 없다. 내부에 무언가 빛난다.', None, 'Crowbar'),
            'fuse_box': InteractiveObject('전원 퓨즈 박스', (745, 195, 60, 95), '뚜껑이 열린 배전반이다. 메인 퓨즈가 누락되어 키패드 전원이 차단되었다.', None, 'Fuse'),
            'creepy_doll': InteractiveObject('기괴한 인형', (525, 540, 60, 80), '환풍구에서 떨어진 봉제 인형이다. 눈 부분이 뒤틀려 있다.', None)
        }
        self.cabinet_open = False
        self.drawer_open = False
        self.vent_open = False
        self.fuse_placed = False
        self.door_unlocked = False
        self.key_picked = False
        
        # Blood drops spawning coordinate
        self.vent_drop_timer = 0
        
    def update_vent_drips(self, particles):
        self.vent_drop_timer -= 1
        if self.vent_drop_timer <= 0:
            self.vent_drop_timer = random.randint(70, 150)
            # Spawn dripping blood drop from vent (x: 560, y: 110)
            particles.append(Particle(560, 110, 0, 0, COLOR_BLOOD, 2.5, 90, 'blood'))

    def draw_background(self, surf, sanity):
        # 1. Base stone wall bricks
        surf.fill(COLOR_BG)
        
        # Render procedural stone block textures
        block_w, block_h = 100, 60
        for y in range(0, HEIGHT - 120, block_h):
            row_offset = (y // block_h) % 2 * 50
            for x in range(-50, WIDTH + 50, block_w):
                bx, by = x + row_offset, y
                rect = (bx, by, block_w, block_h)
                pygame.draw.rect(surf, (15, 13, 20), rect)
                pygame.draw.rect(surf, (5, 4, 7), rect, 1)
                
                # Spooky mold / moss cracks
                if hash(f"{x},{y}") % 11 == 0:
                    pygame.draw.line(surf, (8, 25, 12), (bx + 10, by + 15), (bx + 35, by + 38), 1)
                    pygame.draw.line(surf, (8, 25, 12), (bx + 35, by + 38), (bx + 60, by + 30), 1)

        # 2. Draw old pipe lines running along wall
        pygame.draw.rect(surf, (40, 40, 45), (0, 100, WIDTH, 16))
        pygame.draw.rect(surf, (20, 20, 22), (0, 102, WIDTH, 4))
        # Pipe brackets
        for px in [150, 420, 780]:
            pygame.draw.rect(surf, (70, 70, 75), (px, 94, 15, 28))

        # 3. Draw Ventilation shaft (Vent)
        vx, vy, vw, vh = 500, 60, 120, 60
        if not self.vent_open:
            pygame.draw.rect(surf, (45, 45, 50), (vx, vy, vw, vh))
            pygame.draw.rect(surf, (25, 25, 28), (vx + 4, vy + 4, vw - 8, vh - 8))
            # Grille louvers
            for step in range(8):
                pygame.draw.line(surf, (10, 10, 12), (vx + 12 + step*13, vy + 8), (vx + 12 + step*13, vy + vh - 8), 3)
            # Corner mounting bolts
            for bx, by in [(vx+6, vy+6), (vx+vw-10, vy+6), (vx+6, vy+vh-10), (vx+vw-10, vy+vh-10)]:
                pygame.draw.circle(surf, (90, 90, 95), (bx, by), 3)
        else:
            # Prized open gaping black hole
            pygame.draw.rect(surf, (5, 5, 8), (vx, vy, vw, vh))
            # Hanging broken bent grille
            pygame.draw.line(surf, (40, 40, 42), (vx, vy+vh), (vx - 15, vy+vh+35), 4)
            pygame.draw.line(surf, (40, 40, 42), (vx+vw//3, vy+vh), (vx+vw//3 - 5, vy+vh+28), 3)

        # 4. Draw Bloody Mirror
        mx, my, mw, mh = 200, 150, 140, 180
        # Dark wooden framing
        pygame.draw.rect(surf, (35, 25, 20), (mx - 6, my - 6, mw + 12, mh + 12))
        pygame.draw.rect(surf, (15, 10, 8), (mx - 2, my - 2, mw + 4, mh + 4))
        
        # Gradient reflection mirror glass
        for step in range(mh):
            g_col = (75 + step//4, 80 + step//4, 90 + step//3)
            pygame.draw.line(surf, g_col, (mx, my + step), (mx + mw, my + step))
            
        # Draw terrifying faint ghostly outline reflected behind cracks
        ghost_glow = pygame.Surface((mw, mh), pygame.SRCALPHA)
        pygame.draw.circle(ghost_glow, (150, 160, 200, 16), (mw//2, mh//2 - 10), 32)
        pygame.draw.circle(ghost_glow, (255, 0, 0, 30), (mw//2 - 8, mh//2 - 12), 2)
        pygame.draw.circle(ghost_glow, (255, 0, 0, 30), (mw//2 + 8, mh//2 - 12), 2)
        surf.blit(ghost_glow, (mx, my))

        # Giant crack lines
        pygame.draw.line(surf, (30, 32, 35), (mx, my), (mx+mw-40, my+mh-30), 2)
        pygame.draw.line(surf, (30, 32, 35), (mx+30, my+mh), (mx+mw-10, my+25), 1)
        pygame.draw.line(surf, (220, 220, 225, 55), (mx, my+1), (mx+mw-40, my+mh-29), 1)
        
        # Smeared blood writing using flipped order and mirror-reversed characters
        draw_bloody_char(surf, '5', mx + 30, my + 50, 24, flipped=True)
        draw_bloody_char(surf, '=', mx + 55, my + 50, 24, flipped=True)
        draw_bloody_char(surf, 'E', mx + 80, my + 50, 24, flipped=True)
        
        draw_bloody_char(surf, '8', mx + 30, my + 90, 24, flipped=True)
        draw_bloody_char(surf, '=', mx + 55, my + 90, 24, flipped=True)
        draw_bloody_char(surf, 'H', mx + 80, my + 90, 24, flipped=True)
        
        draw_bloody_char(surf, '3', mx + 30, my + 130, 24, flipped=True)
        draw_bloody_char(surf, '=', mx + 55, my + 130, 24, flipped=True)
        draw_bloody_char(surf, 'T', mx + 80, my + 130, 24, flipped=True)
        
        # Bloody handprints under the mirror
        pygame.draw.rect(surf, (100, 5, 5), (mx + 40, my + mh - 10, 8, 15))
        pygame.draw.circle(surf, (100, 5, 5), (mx + 44, my + mh - 10), 4)

        # 5. Draw Wooden Desk and Drawer
        dx, dy, dw, dh = 100, 480, 280, 180
        # Shadow underneath
        pygame.draw.rect(surf, (5, 4, 6), (dx - 10, dy + dh - 15, dw + 20, 20))
        # Wooden base table body
        pygame.draw.rect(surf, (50, 30, 20), (dx, dy, dw, dh))
        pygame.draw.rect(surf, (25, 15, 10), (dx + 8, dy + 8, dw - 16, dh - 16))
        # Table legs
        pygame.draw.rect(surf, (30, 18, 12), (dx, dy, 18, dh))
        pygame.draw.rect(surf, (30, 18, 12), (dx + dw - 18, dy, 18, dh))
        
        # Drawer drawer board
        drx, dry, drw, drh = 180, 525, 100, 50
        if not self.drawer_open:
            pygame.draw.rect(surf, (25, 15, 10), (drx, dry, drw, drh))
            pygame.draw.rect(surf, (15, 8, 5), (drx + 3, dry + 3, drw - 6, drh - 6))
            # Golden keyhole handle
            pygame.draw.circle(surf, COLOR_GOLD, (drx + drw//2, dry + drh//2), 5)
            pygame.draw.line(surf, (0, 0, 0), (drx + drw//2, dry + drh//2), (drx + drw//2, dry + drh//2 + 5), 2)
        else:
            # Open drawer exposing interior items
            pygame.draw.rect(surf, (8, 5, 3), (drx, dry, drw, drh))
            # Top edge pull out
            pygame.draw.rect(surf, (25, 15, 10), (drx - 5, dry + drh, drw + 10, 15))
            # If crowbar not picked, draw crowbar inside open drawer
            if 'Crowbar' not in player_inventory:
                pygame.draw.line(surf, COLOR_IRON, (drx + 20, dry + 15), (drx + drw - 20, dry + 35), 4)
                pygame.draw.circle(surf, COLOR_BLOOD, (drx + 20, dry + 15), 5, 2) # claw shape
            # Diary notebook resting in drawer
            if not self.vent_open and 'Crowbar' in player_inventory:
                # Still there
                pygame.draw.rect(surf, (139, 69, 19), (drx + 30, dry + 10, 40, 30))
                pygame.draw.rect(surf, (245, 245, 220), (drx + 33, dry + 12, 34, 26))

        # 6. Cabinet
        cx, cy, cw, ch = 460, 280, 180, 380
        # Frame
        pygame.draw.rect(surf, (40, 40, 42), (cx, cy, cw, ch))
        pygame.draw.rect(surf, (20, 20, 22), (cx + 6, cy + 6, cw - 12, ch - 12))
        
        if not self.cabinet_open:
            # Closed cabinet doors
            pygame.draw.rect(surf, (30, 30, 32), (cx + 8, cy + 8, cw//2 - 10, ch - 16))
            pygame.draw.rect(surf, (30, 30, 32), (cx + cw//2 + 2, cy + 8, cw//2 - 10, ch - 16))
            # Handles
            pygame.draw.rect(surf, COLOR_IRON, (cx + cw//2 - 6, cy + ch//2 - 20, 4, 40))
            pygame.draw.rect(surf, COLOR_IRON, (cx + cw//2 + 2, cy + ch//2 - 20, 4, 40))
        else:
            # Open cupboard showing internal shelving
            pygame.draw.rect(surf, (10, 10, 12), (cx + 8, cy + 8, cw - 16, ch - 16))
            # Shelves
            pygame.draw.rect(surf, (25, 25, 28), (cx + 8, cy + ch//3, cw - 16, 8))
            pygame.draw.rect(surf, (25, 25, 28), (cx + 8, cy + ch*2//3, cw - 16, 8))
            
            # Left door swung open
            pygame.draw.polygon(surf, (25, 25, 28), [(cx+8, cy+8), (cx - 70, cy + 30), (cx - 70, cy + ch - 30), (cx+8, cy+ch-8)])
            # Right door swung open
            pygame.draw.polygon(surf, (25, 25, 28), [(cx+cw-8, cy+8), (cx + cw + 70, cy + 30), (cx + cw + 70, cy + ch - 30), (cx+cw-8, cy+ch-8)])
            
            # Resting item: Rusty key on middle shelf
            if not self.key_picked:
                key_y = cy + ch//3 - 8
                pygame.draw.circle(surf, COLOR_GOLD, (cx + cw//2, key_y), 5, 2)
                pygame.draw.line(surf, COLOR_GOLD, (cx + cw//2, key_y + 5), (cx + cw//2, key_y + 16), 2)
                pygame.draw.line(surf, COLOR_GOLD, (cx + cw//2, key_y + 12), (cx + cw//2 + 4, key_y + 12), 2)
                pygame.draw.line(surf, COLOR_GOLD, (cx + cw//2, key_y + 16), (cx + cw//2 + 4, key_y + 16), 2)

        # 7. Ventilation shaft drops Creepy Doll onto floor
        if self.vent_open and 'Fuse' not in player_inventory and not self.fuse_placed:
            # Creepy doll on floor
            doll_x, doll_y = 555, 580
            # Red dress doll
            pygame.draw.ellipse(surf, (200, 100, 100), (doll_x - 18, doll_y, 36, 40))
            pygame.draw.circle(surf, (245, 200, 180), (doll_x, doll_y - 12), 12)
            # Glowing red button eye stitches
            pygame.draw.line(surf, COLOR_NEON_RED, (doll_x - 5, doll_y - 16), (doll_x - 1, doll_y - 12), 2)
            pygame.draw.line(surf, COLOR_NEON_RED, (doll_x + 1, doll_y - 12), (doll_x + 5, doll_y - 16), 2)
            # Floppy black hair
            pygame.draw.arc(surf, (20, 20, 20), (doll_x - 13, doll_y - 23, 26, 20), 0, math.pi, 3)

        # 8. Main Vault Steel Door & Keypad
        # Heavy vault structure
        pygame.draw.rect(surf, (15, 15, 18), (810, 210, 160, 360))
        pygame.draw.rect(surf, (40, 40, 45), (820, 220, 140, 340))
        # Warning stripes on casing
        for i in range(12):
            pygame.draw.polygon(surf, (180, 150, 20), [(810, 210 + i*30), (820, 220 + i*30), (820, 235 + i*30), (810, 225 + i*30)])
            
        if not self.door_unlocked:
            # Vault door locked wheel lock
            pygame.draw.circle(surf, (55, 55, 60), (890, 390), 55)
            pygame.draw.circle(surf, COLOR_IRON, (890, 390), 45, 4)
            # Cross spokes
            for ang in [0, math.pi/4, math.pi/2, math.pi*3/4]:
                dx = int(45 * math.cos(ang))
                dy = int(45 * math.sin(ang))
                pygame.draw.line(surf, COLOR_IRON, (890 - dx, 390 - dy), (890 + dx, 390 + dy), 4)
            pygame.draw.circle(surf, (20, 20, 22), (890, 390), 12)
        else:
            # Slid open vault door showing blinding white exit light!
            pygame.draw.rect(surf, (255, 255, 255), (820, 220, 140, 340))
            # Edge of heavy steel slid panel
            pygame.draw.rect(surf, COLOR_IRON, (945, 220, 30, 340))
            
        # Tiny Keypad box on the wall
        kpx, kpy, kpw, kph = 760, 350, 38, 60
        pygame.draw.rect(surf, (25, 25, 28), (kpx, kpy, kpw, kph))
        pygame.draw.rect(surf, COLOR_IRON, (kpx + 3, kpy + 3, kpw - 6, kph - 6))
        # Small neon screen dot
        dot_color = COLOR_NEON_GREEN if self.fuse_placed else (COLOR_NEON_RED if self.vent_open else (50, 10, 10))
        pygame.draw.rect(surf, dot_color, (kpx + 8, kpy + 10, kpw - 16, 12))

        # 9. Fuse Box panel
        fbx, fby, fbw, fbh = 745, 195, 60, 95
        pygame.draw.rect(surf, (30, 30, 32), (fbx, fby, fbw, fbh))
        pygame.draw.rect(surf, (15, 15, 18), (fbx+4, fby+4, fbw-8, fbh-8))
        if not self.fuse_placed:
            # Empty circular fuse slots with hanging sparks
            pygame.draw.circle(surf, (40, 10, 10), (fbx + fbw//2, fby + fbh//2), 12)
            pygame.draw.circle(surf, (10, 10, 12), (fbx + fbw//2, fby + fbh//2), 8)
        else:
            # Glass fuse installed with bright glowing wire!
            pygame.draw.rect(surf, COLOR_IRON, (fbx + fbw//2 - 6, fby + fbh//2 - 18, 12, 36))
            pygame.draw.rect(surf, (200, 210, 225), (fbx + fbw//2 - 4, fby + fbh//2 - 12, 8, 24))
            pygame.draw.line(surf, COLOR_NEON_GREEN, (fbx + fbw//2, fby + fbh//2 - 10), (fbx + fbw//2, fby + fbh//2 + 10), 3)

# ==============================================================================
# 8. ZOOMED-IN PUZZLE INTERACTION OVERLAYS
# ==============================================================================
class KeypadZoom:
    """Zoomed numeric safe pad to input the escape code 453."""
    def __init__(self):
        self.rect = pygame.Rect(312, 134, 400, 500)
        self.display_text = ""
        self.cursor_flash = 0
        
        # Define button matrix
        # 1-9 buttons, CLEAR(C), 0, ENTER(E)
        self.buttons = {}
        labels = ['1', '2', '3', '4', '5', '6', '7', '8', '9', 'C', '0', 'E']
        for idx, l in enumerate(labels):
            row = idx // 3
            col = idx % 3
            bx = 360 + col * 90
            by = 290 + row * 70
            self.buttons[l] = pygame.Rect(bx, by, 70, 50)

    def draw(self, surf, fuse_active):
        # Semi-transparent backing board
        dim = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        dim.fill((5, 5, 8, 210))
        surf.blit(dim, (0, 0))

        # Main Keypad frame
        pygame.draw.rect(surf, (45, 45, 50), self.rect, 0, 18)
        pygame.draw.rect(surf, (20, 20, 22), self.rect, 5, 18)
        # Golden hazard warnings on frame corners
        pygame.draw.polygon(surf, COLOR_GOLD, [(312, 170), (348, 134), (312, 134)])
        pygame.draw.polygon(surf, COLOR_GOLD, [(712, 170), (676, 134), (712, 134)])
        
        # Display Screen
        pygame.draw.rect(surf, (15, 15, 18), (352, 170, 320, 80), 0, 8)
        pygame.draw.rect(surf, (30, 30, 35), (352, 170, 320, 80), 3, 8)
        
        font_lcd = pygame.font.SysFont("Courier", 35, bold=True)
        if not fuse_active:
            # Dead display
            txt = font_lcd.render("NO POWER", True, (80, 20, 20))
            surf.blit(txt, (422, 192))
        else:
            # Active display
            self.cursor_flash = (self.cursor_flash + 1) % 40
            cursor = "_" if self.cursor_flash < 20 else " "
            
            disp = self.display_text
            if disp == "":
                disp = "----"
                
            txt_color = COLOR_NEON_GREEN if self.display_text == "UNLOCKED" else COLOR_WHITE
            if self.display_text == "WRONG":
                txt_color = COLOR_NEON_RED
                
            txt = font_lcd.render(disp + (cursor if self.display_text not in ["UNLOCKED", "WRONG"] else ""), True, txt_color)
            w_txt = txt.get_width()
            surf.blit(txt, (352 + (320 - w_txt)//2, 192))

        # Render 12 Key Buttons
        font_btn = pygame.font.SysFont("Arial", 25, bold=True)
        mx, my = pygame.mouse.get_pos()
        for label, rect in self.buttons.items():
            is_hover = rect.collidepoint(mx, my) and fuse_active
            btn_col = (75, 75, 80) if is_hover else (50, 50, 55)
            border_col = COLOR_NEON_GREEN if fuse_active else (100, 100, 105)
            
            pygame.draw.rect(surf, btn_col, rect, 0, 6)
            pygame.draw.rect(surf, border_col, rect, 2, 6)
            
            # Text rendering
            btn_lbl = font_btn.render(label, True, COLOR_WHITE if fuse_active else (100, 100, 105))
            w, h = btn_lbl.get_size()
            surf.blit(btn_lbl, (rect.x + (70 - w)//2, rect.y + (50 - h)//2))

        # Render Close Prompt
        font_cl = pygame.font.SysFont(KOREAN_FONTS, 16, italic=True)
        cl_lbl = font_cl.render("화면 바깥을 클릭하여 닫기 (ESC)", True, COLOR_TEXT_LOG)
        surf.blit(cl_lbl, (312 + (400 - cl_lbl.get_width())//2, 600))

    def handle_click(self, mx, my, fuse_active):
        if not fuse_active: return None
        
        for label, rect in self.buttons.items():
            if rect.collidepoint(mx, my):
                synth.play('click')
                if label == 'C':
                    self.display_text = ""
                elif label == 'E':
                    if self.display_text == "453":
                        self.display_text = "UNLOCKED"
                        synth.play('unlock')
                        return "UNLOCK_SUCCESS"
                    else:
                        self.display_text = "WRONG"
                        synth.play('whisper')
                else:
                    if self.display_text in ["UNLOCKED", "WRONG"]:
                        self.display_text = ""
                    if len(self.display_text) < 4:
                        self.display_text += label
        return None

# ==============================================================================
# 8-B. BLOODY HANDWRITTEN PAINTER & GHOST CREEP ENTITY
# ==============================================================================
def draw_bloody_char(surf, char, x, y, size=50, flipped=False):
    """Draws sloppy, textured bloody alphabets and numbers using brushed vector lines and splatters. Supports horizontal mirroring."""
    col = (130, 8, 8)
    col_drip = (80, 5, 5)
    
    def messy_line(x1, y1, x2, y2, thickness):
        if flipped:
            x1 = x - (x1 - x)
            x2 = x - (x2 - x)
        pygame.draw.line(surf, col, (x1, y1), (x2, y2), thickness)
        pygame.draw.circle(surf, col, (x1, y1), thickness // 2 + 1)
        pygame.draw.circle(surf, col, (x2, y2), thickness // 2 + 1)
        if random.random() < 0.25:
            offset_x = random.randint(-3, 3)
            if flipped:
                offset_x = -offset_x
            pygame.draw.circle(surf, col_drip, (x2 + offset_x, y2 + random.randint(4, 12)), thickness // 2)

    def messy_circle(cx, cy, r, thick):
        if flipped:
            cx = x - (cx - x)
        pygame.draw.circle(surf, col, (cx, cy), r, thick)

    if char == 'T':
        messy_line(x - size//2, y - size//2, x + size//2, y - size//2, 8)
        messy_line(x, y - size//2, x, y + size//2, 7)
        dx = x
        pygame.draw.line(surf, col_drip, (dx, y + size//2), (dx, y + size//2 + 15), 3)
        pygame.draw.circle(surf, col_drip, (dx, y + size//2 + 15), 3)
    elif char == 'H':
        messy_line(x - size//3, y - size//2, x - size//3, y + size//2, 7)
        messy_line(x + size//3, y - size//2, x + size//3, y + size//2, 7)
        messy_line(x - size//3, y, x + size//3, y, 8)
        pygame.draw.line(surf, col_drip, (x - size//3 if not flipped else x + size//3, y + size//2), (x - size//3 if not flipped else x + size//3, y + size//2 + 12), 3)
        pygame.draw.line(surf, col_drip, (x + size//3 if not flipped else x - size//3, y + size//2), (x + size//3 if not flipped else x - size//3, y + size//2 + 10), 3)
    elif char == 'E':
        messy_line(x - size//3, y - size//2, x - size//3, y + size//2, 8)
        messy_line(x - size//3, y - size//2, x + size//3, y - size//2, 7)
        messy_line(x - size//3, y, x + size//6, y, 6)
        messy_line(x - size//3, y + size//2, x + size//3, y + size//2, 8)
        pygame.draw.line(surf, col_drip, (x + size//3 if not flipped else x - size//3, y + size//2), (x + size//3 if not flipped else x - size//3, y + size//2 + 12), 3)
    elif char == '=':
        messy_line(x - size//3, y - 6, x + size//3, y - 6, 5)
        messy_line(x - size//3, y + 6, x + size//3, y + 6, 5)
    elif char == '3':
        messy_line(x - size//3, y - size//2, x + size//3, y - size//2, 7)
        messy_line(x + size//3, y - size//2, x + size//3, y, 7)
        messy_line(x - size//6, y, x + size//3, y, 6)
        messy_line(x + size//3, y, x + size//3, y + size//2, 8)
        messy_line(x - size//3, y + size//2, x + size//3, y + size//2, 8)
        pygame.draw.line(surf, col_drip, (x - size//3 if not flipped else x + size//3, y + size//2), (x - size//3 if not flipped else x + size//3, y + size//2 + 14), 3)
        pygame.draw.circle(surf, col_drip, (x - size//3 if not flipped else x + size//3, y + size//2 + 14), 4)
    elif char == '5':
        messy_line(x - size//3, y - size//2, x + size//3, y - size//2, 8)
        messy_line(x - size//3, y - size//2, x - size//3, y, 7)
        messy_line(x - size//3, y, x + size//3, y, 7)
        messy_line(x + size//3, y, x + size//3, y + size//2, 8)
        messy_line(x - size//3, y + size//2, x + size//3, y + size//2, 8)
        pygame.draw.line(surf, col_drip, (x - size//3 if not flipped else x + size//3, y + size//2), (x - size//3 if not flipped else x + size//3, y + size//2 + 12), 3)
    elif char == '8':
        messy_circle(x, y - size//4, size//4 + 3, 5)
        messy_circle(x, y + size//4, size//3 + 3, 6)
        pygame.draw.line(surf, col_drip, (x, y + size//2), (x, y + size//2 + 14), 3)

class GhostEntity:
    """Spooky high-quality ghost silhouette that periodically creeps up on the player in darkness."""
    def __init__(self):
        self.spawn()

    def spawn(self):
        self.active = False
        self.x = random.randint(150, WIDTH - 150)
        self.y = random.randint(150, HEIGHT - 250)
        self.alpha = 0
        self.target_alpha = 190
        self.state = 'FADE_IN'
        self.creepy_speed = random.uniform(1.3, 2.6)
        self.pulse = 0.0
        self.stared_timer = 0
        self.check_cooldown = random.randint(400, 800)

    def update(self, fx, fy, f_radius, mx, my, sanity, shaker, horror_log, jumpscare):
        if not self.active:
            self.check_cooldown -= 1
            if self.check_cooldown <= 0:
                self.check_cooldown = random.randint(500, 900)
                chance = 0.08 + (100.0 - sanity) * 0.004
                if random.random() < chance:
                    self.active = True
                    self.x = random.choice([100, WIDTH - 100])
                    self.y = random.randint(150, HEIGHT - 250)
                    self.state = 'FADE_IN'
                    self.alpha = 0
                    self.stared_timer = 0
                    synth.play('whisper')
                    horror_log.set_message("갑자기 방 안의 공기가 급격히 싸늘해집니다... 등 뒤가 비정상적으로 서늘합니다.")
            return False

        self.pulse += 0.08
        dx = self.x - fx
        dy = self.y - fy
        dist = math.hypot(dx, dy)
        is_illuminated = dist < f_radius

        if self.state == 'FADE_IN':
            self.alpha = min(self.target_alpha, self.alpha + 4)
            if self.alpha >= self.target_alpha:
                self.state = 'CREEP'
        elif self.state == 'CREEP':
            p_dx = mx - self.x
            p_dy = my - self.y
            p_dist = math.hypot(p_dx, p_dy)
            
            if p_dist > 5:
                self.x += (p_dx / p_dist) * self.creepy_speed
                self.y += (p_dy / p_dist) * self.creepy_speed
                
            if p_dist < 40:
                self.state = 'FADE_OUT'
                self.active = False
                jumpscare.trigger()
                shaker.trigger(55)
                return 'JUMPSCARE_TRIGGERED'
                
            if is_illuminated:
                self.stared_timer += 1
                shaker.trigger(2.0)
                if self.stared_timer > 35:
                    self.state = 'FADE_OUT'
                    synth.play('whisper')
                    horror_log.set_message("손전등 빛이 정수를 타격하자 영혼이 흐느끼며 흩어집니다.")
        elif self.state == 'FADE_OUT':
            self.alpha = max(0, self.alpha - 12)
            if self.alpha <= 0:
                self.active = False
                self.spawn()
        return False

    def draw(self, surf, ghost_img=None):
        if not self.active or self.alpha <= 0: return
        
        # High-frequency twitching based on state and frame count
        twitch_x = random.randint(-4, 4) if self.state == 'CREEP' else 0
        twitch_y = random.randint(-4, 4) if self.state == 'CREEP' else 0
        
        if ghost_img:
            # Render the terrifying generated ghost image asset
            pulse_scale = 1.0 + 0.05 * math.sin(self.pulse)
            g_w = int(220 * pulse_scale)
            g_h = int(220 * pulse_scale)
            
            try:
                scaled_img = pygame.transform.scale(ghost_img, (g_w, g_h))
                scaled_img.set_alpha(self.alpha)
                surf.blit(scaled_img, (self.x - g_w // 2 + twitch_x, self.y - g_h // 2 + twitch_y))
            except Exception:
                ghost_img = None  # fallback if draw fails
                
        if not ghost_img:
            # Fallback to vector drawings if image loading failed
            ghost_w, ghost_h = 160, 220
            g_surf = pygame.Surface((ghost_w, ghost_h), pygame.SRCALPHA)
            cx, cy = ghost_w // 2, ghost_h // 2 - 30
            
            # 1. Spooky shadow aura (Red-black gradient mist)
            for r in range(45, 10, -8):
                a_val = int(self.alpha * 0.12 * (1.0 - r / 45.0))
                pygame.draw.ellipse(g_surf, (20, 5, 5, a_val), (cx - r*1.2, cy - r*0.8 + 20, r*2.4, r*1.6 + 60))
                pygame.draw.ellipse(g_surf, (10, 10, 15, a_val), (cx - r, cy - r + 10, r*2, r*2 + 40))
    
            # 2. Distorted, skeletal spine and ribs (Decaying white/gray)
            spine_col = (110, 115, 120, int(self.alpha * 0.85))
            rib_col = (85, 90, 95, int(self.alpha * 0.65))
            # Draw spine joints
            for j in range(7):
                jy = cy + 20 + j * 12
                jx = cx + int(math.sin(self.pulse + j) * 4) # serpentine sway
                pygame.draw.circle(g_surf, spine_col, (jx, jy), 8 - j//2)
                # Draw ribs extending from spine
                if 1 <= j <= 5:
                    w_rib = 20 - j * 2
                    pygame.draw.ellipse(g_surf, rib_col, (jx - w_rib, jy - 3, w_rib*2, 6), 2)
    
            # 3. Spindly, contorted skeletal arms reaching forward (Claw-hands)
            arm_col = (130, 135, 140, int(self.alpha * 0.9))
            blood_col = (140, 10, 15, int(self.alpha * 0.9))
            
            # Left Arm (jointed)
            l_sh_x, l_sh_y = cx - 25, cy + 20
            l_el_x = l_sh_x - 30 + int(math.sin(self.pulse * 1.5) * 6)
            l_el_y = l_sh_y + 25 + int(math.cos(self.pulse) * 4)
            l_ha_x = l_el_x - 35 + int(math.sin(self.pulse * 2.1) * 8)
            l_ha_y = l_el_y + 15 + int(math.cos(self.pulse * 1.7) * 6)
            # Draw left arm segments
            pygame.draw.line(g_surf, arm_col, (l_sh_x, l_sh_y), (l_el_x, l_el_y), 4)
            pygame.draw.line(g_surf, arm_col, (l_el_x, l_el_y), (l_ha_x, l_ha_y), 3)
            # Claw fingers
            for f in range(4):
                fx = l_ha_x - 12 - f * 2
                fy = l_ha_y + 5 + f * 5 + int(math.sin(self.pulse * 3 + f) * 4)
                pygame.draw.line(g_surf, arm_col, (l_ha_x, l_ha_y), (fx, fy), 2)
                pygame.draw.circle(g_surf, blood_col, (fx, fy), 2) # bloody fingertips
    
            # Right Arm (extending differently)
            r_sh_x, r_sh_y = cx + 25, cy + 20
            r_el_x = r_sh_x + 30 + int(math.cos(self.pulse * 1.3) * 6)
            r_el_y = r_sh_y + 20 + int(math.sin(self.pulse * 1.1) * 5)
            r_ha_x = r_el_x + 35 + int(math.cos(self.pulse * 2.3) * 8)
            r_ha_y = r_el_y + 20 + int(math.sin(self.pulse * 1.9) * 7)
            pygame.draw.line(g_surf, arm_col, (r_sh_x, r_sh_y), (r_el_x, r_el_y), 4)
            pygame.draw.line(g_surf, arm_col, (r_el_x, r_el_y), (r_ha_x, r_ha_y), 3)
            # Claw fingers
            for f in range(4):
                fx = r_ha_x + 12 + f * 2
                fy = r_ha_y + 5 + f * 5 + int(math.cos(self.pulse * 3.2 + f) * 4)
                pygame.draw.line(g_surf, arm_col, (r_ha_x, r_ha_y), (fx, fy), 2)
                pygame.draw.circle(g_surf, blood_col, (fx, fy), 2)
    
            # 4. Grotesque pale head base
            pygame.draw.circle(g_surf, (200, 195, 190, int(self.alpha * 0.95)), (cx, cy), 22)
            pygame.draw.circle(g_surf, (150, 145, 140, int(self.alpha * 0.85)), (cx, cy), 22, 1)
    
            # 5. Hollow bleeding eyes
            pygame.draw.circle(g_surf, (5, 5, 8, self.alpha), (cx - 8, cy - 4), 6)
            pygame.draw.circle(g_surf, (5, 5, 8, self.alpha), (cx + 8, cy - 4), 6)
            pygame.draw.line(g_surf, blood_col, (cx - 8, cy), (cx - 9, cy + 25), 2)
            pygame.draw.line(g_surf, blood_col, (cx + 8, cy), (cx + 7, cy + 22), 2)
            pygame.draw.circle(g_surf, COLOR_NEON_RED, (cx - 8, cy - 4), 2)
            pygame.draw.circle(g_surf, COLOR_NEON_RED, (cx + 8, cy - 4), 2)
    
            # 6. Gaping screaming jaw filled with sharp teeth
            pygame.draw.ellipse(g_surf, (5, 5, 8, self.alpha), (cx - 8, cy + 6, 16, 24))
            for tx in range(-6, 8, 4):
                pygame.draw.line(g_surf, (230, 230, 210, self.alpha), (cx + tx, cy + 7), (cx + tx, cy + 11), 1)
                pygame.draw.line(g_surf, (230, 230, 210, self.alpha), (cx + tx, cy + 28), (cx + tx, cy + 24), 1)
    
            # 7. Long, messy black hair strands draping down (partially obscuring eyes)
            hair_col = (10, 10, 12, int(self.alpha * 0.95))
            pygame.draw.ellipse(g_surf, hair_col, (cx - 24, cy - 25, 48, 55), 0)
            for hs in range(16):
                h_len = 35 + (hs % 7) * 8 + int(math.sin(self.pulse * 0.8 + hs) * 3)
                offset_x = -22 + hs * 3
                pygame.draw.line(g_surf, hair_col, (cx + offset_x, cy - 18), (cx + offset_x + int(math.sin(hs)*4), cy - 18 + h_len), 2)
                
            surf.blit(g_surf, (self.x - ghost_w // 2 + twitch_x, self.y - ghost_h // 2 + twitch_y))


# ==============================================================================
# 9. PROCEDURAL JUMPSCARE ENGINE & HIGH-JUICE VISUALS
# ==============================================================================
class JumpscareRenderer:
    """Flashes a terrifying custom vector demon face to shock and disorient the player."""
    def __init__(self):
        self.alpha = 255
        self.timer = 0
        self.noise_offset = 0

    def trigger(self):
        self.timer = 110
        self.alpha = 255
        synth.play('jumpscare')

    def update(self):
        if self.timer > 0:
            self.timer -= 1
            if self.timer < 30:
                self.alpha = int(255 * (self.timer / 30.0))
            return True
        return False

    def draw(self, surf, jumpscare_img=None):
        if self.timer <= 0: return
        
        # Terrifying high-contrast canvas
        sh_x = random.randint(-15, 15)
        sh_y = random.randint(-15, 15)
        
        if jumpscare_img:
            # Render the high-resolution AI-generated demon jumpscare face
            zoom = 1.1 + 0.05 * math.sin(self.timer * 0.4)
            j_w = int(WIDTH * zoom)
            j_h = int(HEIGHT * zoom)
            
            try:
                scaled_img = pygame.transform.scale(jumpscare_img, (j_w, j_h))
                scaled_img.set_alpha(self.alpha)
                surf.blit(scaled_img, (WIDTH // 2 - j_w // 2 + sh_x, HEIGHT // 2 - j_h // 2 + sh_y))
            except Exception:
                jumpscare_img = None
                
        if not jumpscare_img:
            j_surf = pygame.Surface((WIDTH, HEIGHT))
            j_surf.fill((5, 2, 2))
            
            cx, cy = WIDTH // 2 + sh_x, HEIGHT // 2 + sh_y
            
            # 1. Spooky vascular red background lines
            for step in range(12):
                ang = step * math.pi / 6
                ex = cx + int(450 * math.cos(ang))
                ey = cy + int(450 * math.sin(ang))
                pygame.draw.line(j_surf, (130, 10, 15), (cx, cy), (ex, ey), random.randint(2, 6))
                
            # 2. Main grotesque pale head
            pygame.draw.circle(j_surf, (225, 220, 215), (cx, cy), 170)
            for rx, ry in [(-80,-40), (80,-40), (0, 70)]:
                pygame.draw.circle(j_surf, (150, 150, 155), (cx + rx, cy + ry), 45)
                
            # 3. Giant hollow bleeding eyes
            for ex_sign in [-1, 1]:
                ex = cx + ex_sign * 68
                ey = cy - 25
                pygame.draw.circle(j_surf, (0, 0, 0), (ex, ey), 40)
                pygame.draw.rect(j_surf, COLOR_BLOOD, (ex - 12, ey, 24, 180))
                pygame.draw.polygon(j_surf, COLOR_BLOOD, [(ex-12, ey+180), (ex, ey+210), (ex+12, ey+180)])
                
                for vein in range(5):
                    sang = random.uniform(0, 2*math.pi)
                    vx = ex + int(random.uniform(15, 30) * math.cos(sang))
                    vy = ey + int(random.uniform(15, 30) * math.sin(sang))
                    pygame.draw.line(j_surf, COLOR_NEON_RED, (ex, ey), (int(vx), int(vy)), 2)
                    
                pygame.draw.circle(j_surf, COLOR_NEON_RED, (ex, ey), 10)
                pygame.draw.circle(j_surf, COLOR_WHITE, (ex, ey), 3)
    
            # 4. Gaping black vertical jaw
            jaw_rect = (cx - 55, cy + 35, 110, 130)
            pygame.draw.rect(j_surf, (5, 5, 8), jaw_rect, 0, 25)
            
            # Razor-sharp yellowed teeth spikes
            for step in range(5):
                tx = cx - 45 + step*22
                pygame.draw.polygon(j_surf, (230, 220, 180), [(tx - 8, cy+38), (tx + 8, cy+38), (tx, cy+62)])
                pygame.draw.polygon(j_surf, (230, 220, 180), [(tx - 8, cy+155), (tx + 8, cy+155), (tx, cy+130)])
    
            if self.alpha < 255:
                j_surf.set_alpha(self.alpha)
                
            surf.blit(j_surf, (0, 0))

# ==============================================================================
# 10. SCROLLING horror TEXT LOG SYSTEM
# ==============================================================================
class HorrorLog:
    def __init__(self):
        self.message = ""
        self.target_message = ""
        self.type_timer = 0
        self.type_speed = 1 # frame delay per character
        
    def set_message(self, text):
        self.target_message = text
        self.message = ""
        self.type_timer = 0

    def update(self):
        if len(self.message) < len(self.target_message):
            self.type_timer += 1
            if self.type_timer >= self.type_speed:
                self.type_timer = 0
                self.message += self.target_message[len(self.message)]
                if len(self.message) % 3 == 0:
                    synth.play('click')

    def draw(self, surf, font):
        # Create a semi-transparent dark banner just above the bottom inventory dashboard
        banner_h = 38
        banner_y = HEIGHT - 120 - banner_h
        
        banner = pygame.Surface((WIDTH, banner_h), pygame.SRCALPHA)
        banner.fill((12, 10, 16, 210)) # Semi-transparent dark purple-black
        
        # Draw thin crimson borders
        pygame.draw.line(banner, (150, 10, 20, 220), (0, 0), (WIDTH, 0), 1)
        pygame.draw.line(banner, (150, 10, 20, 220), (0, banner_h - 1), (WIDTH, banner_h - 1), 1)
        
        surf.blit(banner, (0, banner_y))
        
        # Draw spooky typewriter log text inside the banner
        render_msg = font.render(self.message, True, COLOR_TEXT_LOG)
        text_y = banner_y + (banner_h - render_msg.get_height()) // 2
        surf.blit(render_msg, (30, text_y))

# ==============================================================================
# 11. MAIN HORROR ESCAPE LOOP & SCENE STATE CONTROLLER
# ==============================================================================
def draw_start_menu(surf, frame_count):
    # Monochromatic scanning CRT monitor screen
    # Background is a deep, warm dark red
    surf.fill((15, 3, 3))
    
    # Render organic screen flicker
    flicker = random.uniform(0.92, 1.04)
    
    # CRT monitor curved outer bezel
    pygame.draw.rect(surf, (30, 20, 20), (20, 20, WIDTH - 40, HEIGHT - 40), 0, 24)
    pygame.draw.rect(surf, (10, 5, 5), (20, 20, WIDTH - 40, HEIGHT - 40), 8, 24)
    pygame.draw.rect(surf, (5, 2, 2), (28, 28, WIDTH - 56, HEIGHT - 56), 6, 20)
    
    # Inside screen
    screen_rect = pygame.Rect(40, 40, WIDTH - 80, HEIGHT - 80)
    pygame.draw.rect(surf, (8, 1, 1), screen_rect, 0, 12)
    
    # CRT Phosphor glow (soft red gradient radial overlay)
    glow_surf = pygame.Surface((WIDTH - 80, HEIGHT - 80), pygame.SRCALPHA)
    pygame.draw.rect(glow_surf, (180, 10, 15, int(26 * flicker)), (0, 0, WIDTH - 80, HEIGHT - 80), 0, 12)
    surf.blit(glow_surf, (40, 40))
    
    # CRT Scanlines (horizontal scanlines with alpha)
    for y in range(40, HEIGHT - 40, 3):
        s_line = pygame.Surface((WIDTH - 80, 1), pygame.SRCALPHA)
        s_line.fill((0, 0, 0, 75))
        surf.blit(s_line, (40, y))
        
    # Fonts
    font_terminal = pygame.font.SysFont(KOREAN_FONTS, 18, bold=True)
    font_title = pygame.font.SysFont("Impact", 85)
    
    # Glitch screen shake offset occasionally
    offset_x = random.randint(-2, 2) if random.random() < 0.04 else 0
    offset_y = random.randint(-2, 2) if random.random() < 0.04 else 0

    # Draw Title "NODE 333" at the top
    title_lbl = font_title.render("NODE 333", True, (int(220 * flicker), 15, 15))
    surf.blit(title_lbl, (WIDTH // 2 - title_lbl.get_width() // 2 + offset_x, 70 + offset_y))
    
    # Blinking prompt cursor for title
    if (frame_count // 22) % 2 == 0:
        pygame.draw.rect(surf, (220, 15, 15), (WIDTH // 2 + title_lbl.get_width() // 2 + 10, 85, 18, 55))

    # Story logs in English
    story_lines = [
        "SYS_STATUS: ROOM_LOCKDOWN_PROTOCOL_ACTIVE",
        "DATE: MAY 30, 1986 | TIME: 03:33:09 AM | LOCATION: SECTOR_333",
        "============================================================",
        "RECOVERY LOG - FILE_AG_SUBJECT_453.txt",
        "------------------------------------------------------------",
        "They abandoned me down here... sealed the heavy steel vault.",
        "The power fuse is missing. The lock keypad is completely dead.",
        "Something is crawling inside the ventilation shaft...",
        "They hate the light. Focus the spotlight directly to burn them.",
        "I hid a spare high-voltage fuse inside that god-awful doll.",
        "Pry open the vent using the crowbar to release it.",
        "Use the pills in the inventory to calm the heartbeat thumps.",
        "The vault code... I wrote the formula on the mirror in blood.",
        "MIRROR CLUE IS REVERSED. THE EQUATION: (T * H * E) + 333",
        "Multiply the mirrored characters. Enter the sum to escape.",
        "------------------------------------------------------------",
        "WARNING: SANITY CORRUPTION DETECTED. SPECTRES ARE CLOSE.",
        "PRESS SPACEBAR TO CONNECT TERMINAL INTERFACE_"
    ]
    
    # Typewriter character progression based on frames
    chars_to_show = int(frame_count * 1.8)
    
    line_y = 195
    current_char_count = 0
    for idx, line in enumerate(story_lines):
        if chars_to_show < current_char_count:
            break
        
        # Min length
        show_len = int(min(len(line), chars_to_show - current_char_count))
        substring = line[:show_len]
        current_char_count += len(line)
        
        # Color coding
        if "SYS_STATUS" in line or "WARNING" in line:
            text_color = (255, 30, 30)
        elif "===" in line:
            text_color = (130, 35, 35)
        elif "PRESS SPACEBAR" in line:
            pulse_alpha = abs(math.sin(frame_count * 0.06))
            text_color = (int(250 * pulse_alpha), int(220 * pulse_alpha), int(20 * pulse_alpha))
        else:
            text_color = (210, 195, 185)
            
        # Flicker color (clamped safely between 0 and 255 to prevent Pygame value crashes)
        text_color = (
            min(255, max(0, int(text_color[0] * flicker))),
            min(255, max(0, int(text_color[1] * flicker))),
            min(255, max(0, int(text_color[2] * flicker)))
        )
        
        text_surf = font_terminal.render(substring, True, text_color)
        surf.blit(text_surf, (80 + offset_x, line_y + offset_y))
        line_y += 26

    # Curved screen reflection glare
    reflection_surf = pygame.Surface((WIDTH - 80, HEIGHT - 80), pygame.SRCALPHA)
    pygame.draw.polygon(reflection_surf, (255, 255, 255, 6), [(0, 0), (WIDTH - 80, 0), (0, HEIGHT - 200)])
    surf.blit(reflection_surf, (40, 40))

def draw_victory_screen(surf, frame_count):
    surf.fill((255, 255, 255))
    
    # Fade victory glow out of darkness
    dim = pygame.Surface((WIDTH, HEIGHT))
    dim.fill((255, 255, 255))
    
    font_vic = pygame.font.SysFont(KOREAN_FONTS, 32, bold=True)
    lbl_vic1 = font_vic.render("탈출에 성공했습니다...", True, (20, 20, 25))
    lbl_vic2 = font_vic.render("과연 당신은 깨어난 것일까요?", True, (120, 10, 15))
    
    surf.blit(lbl_vic1, (WIDTH//2 - lbl_vic1.get_width()//2, HEIGHT//3))
    if frame_count % 120 > 50:
        surf.blit(lbl_vic2, (WIDTH//2 - lbl_vic2.get_width()//2, HEIGHT//2))

def draw_death_screen(surf, frame_count):
    surf.fill((5, 1, 2))
    
    font_ded = pygame.font.SysFont("Impact", 65)
    font_cl = pygame.font.SysFont(KOREAN_FONTS, 18, bold=True)
    
    pulse = math.sin(frame_count * 0.12) * 5
    lbl_ded = font_ded.render("LOST IN ROOM 333", True, COLOR_NEON_RED)
    surf.blit(lbl_ded, (WIDTH//2 - lbl_ded.get_width()//2 + int(pulse), HEIGHT//3))
    
    lbl_retry = font_cl.render("R키를 눌러 공포의 굴레로 회귀하기...", True, COLOR_TEXT_LOG)
    surf.blit(lbl_retry, (WIDTH//2 - lbl_retry.get_width()//2, HEIGHT//2 + 50))

# Shared inventories
player_inventory = []
selected_item = None

def main():
    global selected_item
    
    # Initialize Game System Components
    scene = RoomScene()
    flashlight = Flashlight()
    sanity_sys = SanitySystem()
    shaker = ScreenShake()
    jumpscare = JumpscareRenderer()
    horror_log = HorrorLog()
    ghost = GhostEntity()
    
    # Load custom external high-resolution graphics if available (with fallback support)
    script_dir = os.path.dirname(os.path.abspath(__file__))
    assets_dir = os.path.join(script_dir, "assets", "images")
    
    ghost_img = None
    jumpscare_img = None
    
    try:
        ghost_path = os.path.join(assets_dir, "ghost.png")
        if os.path.exists(ghost_path):
            ghost_img = pygame.image.load(ghost_path).convert_alpha()
    except Exception as e:
        print(f"Failed to load ghost image: {e}")
        
    try:
        jumpscare_path = os.path.join(assets_dir, "jumpscare.png")
        if os.path.exists(jumpscare_path):
            jumpscare_img = pygame.image.load(jumpscare_path).convert_alpha()
    except Exception as e:
        print(f"Failed to load jumpscare image: {e}")
    
    # Fonts
    font_msg = pygame.font.SysFont(KOREAN_FONTS, 18, bold=True)
    font_log = pygame.font.SysFont(KOREAN_FONTS, 20, bold=True)
    font_tooltip = pygame.font.SysFont(KOREAN_FONTS, 14, bold=True)
    
    # Text Log setup
    horror_log.set_message("정적 속에서 깨어납니다... 이곳은 대체 어디일까요? (마우스로 주변을 조사하세요)")
    
    # Particle tracking
    particles = []
    
    # Random creepy sound triggers
    creepy_sound_timer = random.randint(300, 700)
    
    # Loop State
    state = 'MENU'
    frame_count = 0
    active_jumpscare = False
    
    # Safe digital keypad instance
    keypad = KeypadZoom()
    
    # Jumpscare cooldown prevents constant scare triggers
    mirror_jumpscare_triggered = False
    doll_jumpscare_triggered = False
    
    # Sound synth background startup
    synth.start_bgm()
    
    running = True
    while running:
        dt = 1.0 # fixed timestep
        frame_count += 1
        
        # Screen Shaking adjustments
        shaker.update()
        sh_offset_x, sh_offset_y = shaker.get_offset()
        
        # Mouse Position
        mx, my = pygame.mouse.get_pos()
        
        # Events handling
        events = pygame.event.get()
        for event in events:
            if event.type == pygame.QUIT:
                running = False
                
            elif event.type == pygame.KEYDOWN:
                if state == 'MENU':
                    if event.key == pygame.K_SPACE:
                        state = 'PLAYING'
                        synth.play('pickup')
                        horror_log.set_message("칠흑 같은 어둠입니다. 손전등 빛에 의지해 탈출할 단서를 찾아야만 합니다.")
                elif state in ['KEYPAD_ZOOM', 'MIRROR_ZOOM', 'DIARY_ZOOM']:
                    if event.key == pygame.K_ESCAPE:
                        state = 'PLAYING'
                        synth.play('click')
                elif state == 'DEATH':
                    if event.key == pygame.K_r:
                        # Full Reset
                        scene = RoomScene()
                        flashlight = Flashlight()
                        sanity_sys = SanitySystem()
                        shaker = ScreenShake()
                        jumpscare = JumpscareRenderer()
                        horror_log = HorrorLog()
                        player_inventory.clear()
                        selected_item = None
                        mirror_jumpscare_triggered = False
                        doll_jumpscare_triggered = False
                        horror_log.set_message("공포의 지하실로 다시 되돌아왔습니다. 이번에는 살 수 있을까요?")
                        state = 'PLAYING'
                        synth.start_bgm()
                        
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                # Play mechanical click
                if state == 'PLAYING':
                    # Inventory Bar slots hit detection
                    inv_hit = False
                    for i in range(4):
                        slot_rect = pygame.Rect(320 + i*85, 675, 70, 70)
                        if slot_rect.collidepoint(mx, my):
                            inv_hit = True
                            if i < len(player_inventory):
                                item = player_inventory[i]
                                if item == 'Pill Bottle':
                                    # Consume pills immediately!
                                    player_inventory.remove('Pill Bottle')
                                    sanity_sys.sanity = min(100.0, sanity_sys.sanity + 35.0)
                                    synth.play('swallow')
                                    selected_item = None
                                    horror_log.set_message("신경안정제를 삼켰습니다. 요동치던 영혼이 서서ly 진정됩니다.")
                                else:
                                    if selected_item == item:
                                        selected_item = None # deselect
                                        synth.play('click')
                                    else:
                                        selected_item = item
                                        synth.play('pickup')
                            else:
                                selected_item = None
                                
                    if not inv_hit:
                        # Click room items inside flashlight spotlight
                        for name, obj in scene.objects.items():
                            if obj.is_hovered(flashlight.x, flashlight.y, flashlight.radius, mx, my):
                                # Logic checks for selected tools
                                if obj.required_item:
                                    if selected_item == obj.required_item:
                                        # Use item successfully!
                                        if name == 'drawer':
                                            scene.drawer_open = True
                                            obj.description = "서랍 속에 책상 주인의 일기장과 철제 크로우바가 들여다보입니다."
                                            player_inventory.remove('Rusty Key')
                                            selected_item = None
                                            synth.play('unlock')
                                            horror_log.set_message("녹슨 서랍장에 오래된 열쇠가 딱 들어맞아 맞물리며 소리를 내며 열렸습니다.")
                                        elif name == 'vent':
                                            scene.vent_open = True
                                            obj.description = "환풍구 그릴이 비틀려 바닥으로 벌어졌습니다."
                                            player_inventory.remove('Crowbar')
                                            selected_item = None
                                            synth.play('unlock')
                                            shaker.trigger(22)
                                            # Drops Creepy doll
                                            horror_log.set_message("크로우바 지렛대로 그릴을 뜯어냈습니다. 환풍구 내부에서 인형 하나가 떨어집니다!")
                                        elif name == 'fuse_box':
                                            scene.fuse_placed = True
                                            obj.description = "전원 퓨즈가 온전히 박혀 있어 번호 키패드가 전력을 복구했습니다."
                                            player_inventory.remove('Fuse')
                                            selected_item = None
                                            synth.play('unlock')
                                            # Trigger sparks sparks
                                            for _ in range(25):
                                                particles.append(Particle(fbx := 775, fby := 242, random.uniform(-4, 4), random.uniform(-6, 2), COLOR_NEON_GREEN, 3, 40, 'spark'))
                                            horror_log.set_message("배전반에 고압 퓨즈를 정상 체결하자 스파크와 함께 키패드 보드가 밝아집니다.")
                                    else:
                                        # Clicked without required item or wrong item
                                        synth.play('whisper')
                                        horror_log.set_message(obj.description)
                                else:
                                    # Regular click action without item requirements
                                    if name == 'cabinet':
                                        if not scene.cabinet_open:
                                            scene.cabinet_open = True
                                            synth.play('door_creak')
                                            obj.description = "철문이 비틀리며 열렸습니다. 먼지가 자욱하고 선반에 무언가 있습니다."
                                            horror_log.set_message("수납장이 불길한 마찰음과 함께 삐걱거리며 문이 활짝 열립니다.")
                                        else:
                                            if not scene.key_picked:
                                                scene.key_picked = True
                                                player_inventory.append('Rusty Key')
                                                synth.play('pickup')
                                                horror_log.set_message("선반 구석에 묵직한 고대 황동 '녹슨 열쇠'를 주워 가방에 챙겼습니다.")
                                    elif name == 'drawer' and scene.drawer_open:
                                        if 'Crowbar' not in player_inventory and not scene.vent_open:
                                            player_inventory.append('Crowbar')
                                            synth.play('pickup')
                                            horror_log.set_message("서랍 속에서 굳건한 쇠 지렛대 '크로우바'를 수집했습니다.")
                                        elif 'Crowbar' in player_inventory and not scene.vent_open:
                                            # Read diary overlay instead
                                            state = 'DIARY_ZOOM'
                                            synth.play('pickup')
                                        elif scene.vent_open:
                                            # Read diary
                                            state = 'DIARY_ZOOM'
                                            synth.play('pickup')
                                    elif name == 'creepy_doll' and scene.vent_open and not scene.fuse_placed:
                                        # Click doll
                                        if not doll_jumpscare_triggered:
                                            doll_jumpscare_triggered = True
                                            state = 'JUMPSCARE'
                                            active_jumpscare = True
                                            jumpscare.trigger()
                                            shaker.trigger(45)
                                            flashlight.kill_flashlight(120) # flash blackout
                                            
                                            # Give fuse inside doll heart
                                            player_inventory.append('Fuse')
                                            player_inventory.append('Pill Bottle') # Bonus pill to save sanity
                                            scene.objects['creepy_doll'].description = "헤집어진 인형입니다. 이제 아무것도 들어있지 않습니다."
                                            horror_log.set_message("기괴한 인형 복부 속에서 붉은 전선이 감긴 퓨즈와 신경안정제 병을 필사적으로 수집했습니다!")
                                        else:
                                            synth.play('whisper')
                                            horror_log.set_message(obj.description)
                                    elif name == 'mirror':
                                        if not mirror_jumpscare_triggered:
                                            mirror_jumpscare_triggered = True
                                            state = 'JUMPSCARE'
                                            active_jumpscare = True
                                            jumpscare.trigger()
                                            shaker.trigger(45)
                                            flashlight.kill_flashlight(120)
                                            horror_log.set_message("산산조각 난 거울면에 뒤틀린 환상이 비치며 머릿속을 찌르는 비명소리가 울려퍼집니다!")
                                        else:
                                            state = 'MIRROR_ZOOM'
                                            synth.play('pickup')
                                    elif name == 'vault_door' and scene.door_unlocked:
                                        # Escaped victory!
                                        state = 'VICTORY'
                                        synth.play('door_creak')
                                        synth.stop_bgm()
                                    else:
                                        # Zoom to keypad or standard description
                                        if obj.target_state:
                                            state = obj.target_state
                                            synth.play('pickup')
                                        else:
                                            synth.play('click')
                                            horror_log.set_message(obj.description)
                                            
                elif state == 'KEYPAD_ZOOM':
                    # Check button clicking onsafe keypad close up
                    # Click screen boundaries check to close keypad overlay
                    if not keypad.rect.collidepoint(mx, my):
                        state = 'PLAYING'
                        synth.play('click')
                    else:
                        kp_res = keypad.handle_click(mx, my, scene.fuse_placed)
                        if kp_res == "UNLOCK_SUCCESS":
                            scene.door_unlocked = True
                            scene.objects['vault_door'].description = "메인 창살 잠금 해제 완료. 열고 탈출하세요."
                            state = 'PLAYING'
                            shaker.trigger(30)
                            horror_log.set_message("철가방 금고에 전기 신호음이 울리며 메인 육중한 강철 문의 거대한 기어가 개방됩니다!")
                            
                elif state in ['DIARY_ZOOM', 'MIRROR_ZOOM']:
                    # Exit zoom by clicking anywhere outside or on screen
                    state = 'PLAYING'
                    synth.play('click')

        # ==============================================================================
        # REAL-TIME SYSTEM UPDATES
        # ==============================================================================
        if state == 'PLAYING':
            # Random dynamic creepy ambient ghost sound player
            creepy_sound_timer -= 1
            if creepy_sound_timer <= 0:
                # Play sound every 8 - 20 seconds
                creepy_sound_timer = random.randint(480, 1200)
                c_snd = random.choice(['whisper', 'weeping_ghost', 'distant_screech'])
                synth.play(c_snd)
                
                # Show spooky log descriptions
                if random.random() < 0.6:
                    if c_snd == 'weeping_ghost':
                        horror_log.set_message("어둠 속에서 정체 모를 슬픈 여인의 흐느낌 소리가 서늘하게 메아리칩니다...")
                    elif c_snd == 'distant_screech':
                        horror_log.set_message("저 먼 벽면 깊은 곳에서 날카롭고 괴기스러운 금속 비명 소리가 들려옵니다...")
                    elif c_snd == 'whisper':
                        horror_log.set_message("귓가에 정체불명의 낮고 스산한 영혼들의 속삭임이 스쳐 지나갑니다...")
            
            # Update random active ghost creepy entity
            ghost_res = ghost.update(flashlight.x, flashlight.y, flashlight.radius, mx, my, sanity_sys.sanity, shaker, horror_log, jumpscare)
            if ghost_res == 'JUMPSCARE_TRIGGERED':
                state = 'JUMPSCARE'
                active_jumpscare = True
                sanity_sys.sanity = max(0.0, sanity_sys.sanity - 45.0)
                flashlight.kill_flashlight(120)
                
            # Flashlight flickers logic check
            spark_spwn = flashlight.update(mx, my, sanity_sys.sanity)
            if spark_spwn:
                # Add flashlight glitching electric sparks
                shaker.trigger(4)
                for _ in range(8):
                    particles.append(Particle(flashlight.x, flashlight.y, random.uniform(-3, 3), random.uniform(-3, 3), COLOR_FLASHLIGHT, 2, 25, 'spark'))
            
            # Sanity meter logic drain check & heartbeat thump screen shake trigger
            heartbeat_thump = sanity_sys.update(flashlight.x, flashlight.y, flashlight.radius, flashlight.is_dead, dt)
            if heartbeat_thump:
                # Screen thump pulse increases as sanity declines
                thump_intensity = int(1.5 + (100.0 - sanity_sys.sanity) * 0.08)
                shaker.trigger(thump_intensity)
            
            # If Sanity fully consumed, death triggers!
            if sanity_sys.sanity <= 0.0:
                state = 'JUMPSCARE'
                active_jumpscare = True
                jumpscare.trigger()
                flashlight.kill_flashlight(300)
                horror_log.set_message("어둠에 삼켜져 영원히 탈출하지 못했습니다...")
            
            # Vent drip and splash logic check
            scene.update_vent_drips(particles)
            
            # Floating dust motes inside flashlight beam
            if frame_count % 3 == 0 and not flashlight.is_dead:
                # Spawn dust
                sang = random.uniform(0, 2*math.pi)
                dust_r = random.uniform(10, flashlight.radius)
                dx = flashlight.x + dust_r * math.cos(sang)
                dy = flashlight.y + dust_r * math.sin(sang)
                particles.append(Particle(dx, dy, random.uniform(-0.3, 0.3), random.uniform(-0.2, 0.1), (220, 220, 240), random.uniform(1, 2.5), 80, 'dust'))

        elif state == 'JUMPSCARE':
            res = jumpscare.update()
            shaker.trigger(25) # violent continuous shaking during jumpscare
            if not res:
                active_jumpscare = False
                if sanity_sys.sanity <= 0.0:
                    state = 'DEATH'
                    synth.stop_bgm()
                else:
                    state = 'PLAYING'
                    
        # Update particles list
        for p in particles[:]:
            p.update()
            if p.timer <= 0 or p.y > HEIGHT - 120:
                # Splash blood on floor
                if p.type == 'blood' and p.y > HEIGHT - 130:
                    for _ in range(5):
                        particles.append(Particle(p.x, HEIGHT - 122, random.uniform(-1.5, 1.5), random.uniform(-1, 0), COLOR_BLOOD, 1.5, 15, 'spark'))
                particles.remove(p)

        # Update log character generation
        horror_log.update()

        # ==============================================================================
        # RENDERING SCENE DISPLAY LAYER
        # ==============================================================================
        # Apply screen shakes offsets to main scene blitting
        draw_surf = pygame.Surface((WIDTH, HEIGHT))
        
        if state in ['PLAYING', 'KEYPAD_ZOOM', 'DIARY_ZOOM', 'MIRROR_ZOOM', 'JUMPSCARE']:
            scene.draw_background(draw_surf, sanity_sys.sanity)
            
            # Draw any phantoms crawling in the dark area
            sanity_sys.draw_shadows(draw_surf)
            
            # Draw active creepy ghost entity (will be shadowed by flashlight overlay!)
            ghost.draw(draw_surf, ghost_img)
            
            # Draw all visual particles
            for p in particles:
                p.draw(draw_surf)
                
            # Apply dynamic Flashlight darkness cone overlay
            flashlight.draw(draw_surf)
            
            # Render interactive hover tooltips
            hover_obj = None
            if state == 'PLAYING':
                for name, obj in scene.objects.items():
                    if obj.is_hovered(flashlight.x, flashlight.y, flashlight.radius, mx, my):
                        hover_obj = obj
            
            # Draw Room escape Bottom Dash Interface (Inventory Slot Dashboard & Sanity)
            pygame.draw.rect(draw_surf, COLOR_INV_BG, (0, HEIGHT - 120, WIDTH, 120))
            pygame.draw.line(draw_surf, COLOR_BLOOD, (0, HEIGHT - 120), (WIDTH, HEIGHT - 120), 2)
            
            # A) Print custom typewriter Log message
            horror_log.draw(draw_surf, font_log)
            
            # B) Render custom aesthetic Neon Sanity ECG monitor
            # Draw ECG grid border
            pygame.draw.rect(draw_surf, (25, 20, 30), (40, HEIGHT - 110, 220, 100), 2, 8)
            # Pulse logic waves
            ecg_col = COLOR_NEON_GREEN if sanity_sys.sanity > 50.0 else (COLOR_GOLD if sanity_sys.sanity > 25.0 else COLOR_NEON_RED)
            ecg_pts = []
            
            # ECG speed up based on high panic heartbeats
            wave_freq = 0.08 + (100.0 - sanity_sys.sanity) * 0.002
            for px in range(210):
                t_val = frame_count * wave_freq - px * 0.1
                # ECG heartbeat wave simulation
                ecg_y = 0.0
                mod = px % 70
                if mod < 10:
                    # QRS peak complex simulation
                    if mod == 2: ecg_y = 5.0
                    elif mod == 4: ecg_y = -35.0
                    elif mod == 6: ecg_y = 45.0
                    elif mod == 8: ecg_y = -8.0
                else:
                    # Faint resting noise
                    ecg_y = math.sin(t_val) * 2.0
                    
                # Dampen amplitude if dead
                if sanity_sys.sanity <= 0.0:
                    ecg_y = 0.0
                    
                ecg_pts.append((250 - px, HEIGHT - 60 + int(ecg_y)))
                
            if len(ecg_pts) > 1 and sanity_sys.sanity > 0.0:
                pygame.draw.lines(draw_surf, ecg_col, False, ecg_pts, 2)
            else:
                # Flatline
                pygame.draw.line(draw_surf, COLOR_NEON_RED, (40, HEIGHT - 60), (250, HEIGHT - 60), 2)
                
            # Text layout overlaying ECG
            lbl_san = font_tooltip.render(f"SANITY: {int(sanity_sys.sanity)}%", True, ecg_col)
            draw_surf.blit(lbl_san, (50, HEIGHT - 105))
            
            # C) Inventory slots drawing
            # 4 Slots
            for i in range(4):
                slot_rect = pygame.Rect(320 + i*85, HEIGHT - 100, 70, 70)
                is_selected = False
                
                # Check item selected
                if i < len(player_inventory) and player_inventory[i] == selected_item:
                    is_selected = True
                    
                slot_bg = (30, 25, 35) if is_selected else (15, 12, 20)
                border_col = COLOR_NEON_RED if is_selected else COLOR_DARK_GRAY
                
                pygame.draw.rect(draw_surf, slot_bg, slot_rect, 0, 8)
                pygame.draw.rect(draw_surf, border_col, slot_rect, 2, 8)
                
                # Draw Item vector icon graphics
                if i < len(player_inventory):
                    item_name = player_inventory[i]
                    ix, iy = slot_rect.x + 35, slot_rect.y + 35
                    
                    if item_name == 'Rusty Key':
                        # Draw beautiful loop brass key
                        pygame.draw.circle(draw_surf, COLOR_GOLD, (ix, iy - 10), 9, 2)
                        pygame.draw.line(draw_surf, COLOR_GOLD, (ix, iy - 1), (ix, iy + 18), 3)
                        # Teeth
                        pygame.draw.line(draw_surf, COLOR_GOLD, (ix, iy + 10), (ix + 6, iy + 10), 2)
                        pygame.draw.line(draw_surf, COLOR_GOLD, (ix, iy + 15), (ix + 6, iy + 15), 2)
                        
                    elif item_name == 'Crowbar':
                        # Draw silver prying crowbar
                        pygame.draw.line(draw_surf, COLOR_IRON, (ix - 15, iy + 18), (ix + 12, iy - 15), 4)
                        # Red claws
                        pygame.draw.arc(draw_surf, COLOR_BLOOD, (ix + 6, iy - 22, 14, 14), math.pi, 2*math.pi, 3)
                        
                    elif item_name == 'Fuse':
                        # High voltage electric glass cylinder fuse
                        pygame.draw.rect(draw_surf, COLOR_IRON, (ix - 8, iy - 16, 16, 32))
                        pygame.draw.rect(draw_surf, (200, 210, 240), (ix - 5, iy - 10, 10, 20))
                        pygame.draw.line(draw_surf, COLOR_GOLD, (ix, iy - 10), (ix, iy + 10), 2) # copper coil
                        
                    elif item_name == 'Pill Bottle':
                        # Small pharmaceutical pill jar
                        pygame.draw.rect(draw_surf, COLOR_WHITE, (ix - 10, iy - 14, 20, 30), 0, 4)
                        pygame.draw.rect(draw_surf, COLOR_NEON_RED, (ix - 10, iy - 14, 20, 6), 0, 2) # Red cap
                        # Red Cross symbol
                        pygame.draw.line(draw_surf, COLOR_BLOOD, (ix - 5, iy + 2), (ix + 5, iy + 2), 3)
                        pygame.draw.line(draw_surf, COLOR_BLOOD, (ix, iy - 3), (ix, iy + 7), 3)
            
            # D) Zoom UI Overlays
            if state == 'KEYPAD_ZOOM':
                keypad.draw(draw_surf, scene.fuse_placed)
            elif state == 'DIARY_ZOOM':
                # Render old paper diary sheet
                dim = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                dim.fill((5, 5, 8, 200))
                draw_surf.blit(dim, (0, 0))
                
                paper_rect = pygame.Rect(262, 90, 500, 560)
                pygame.draw.rect(draw_surf, (245, 240, 215), paper_rect, 0, 16) # Pale sepia
                pygame.draw.rect(draw_surf, (139, 69, 19), paper_rect, 4, 16)   # Leather border
                
                # Diary handwritten texts
                font_title = pygame.font.SysFont(KOREAN_FONTS, 28, bold=True)
                font_body = pygame.font.SysFont(KOREAN_FONTS, 16, italic=True)
                
                t_lbl = font_title.render("가로막힌 자의 최후 일지", True, (40, 20, 10))
                draw_surf.blit(t_lbl, (262 + (500 - t_lbl.get_width())//2, 130))
                
                # Spooky notes
                notes = [
                    "1986년 5월 30일...",
                    "놈들이 나를 이 지옥 같은 '333호 대기실'에 가두었다.",
                    "",
                    "잠금 장치의 메인 전력이 끊겼다. 배전반을 가동하려면",
                    "인형의 갈라진 뱃속에 숨겨놓은 퓨즈가 반드시 필요하다.",
                    "",
                    "그리고 탈출을 위한 보안 키패드의 최종 비밀번호는...",
                    "이 비극의 방을 핏빛 유리에 적힌 문자들로 치환한 값이다.",
                    "단서는 피의 잔상에 남아있다: (T * H * E) + ROOM_NUMBER",
                    "",
                    "그것이 우리 모든 죄악의 합이다. 살아서 나가기를...",
                    "",
                    "※ 인벤토리의 신경안정제(Pills)는 정신력을 회복해준다."
                ]
                for idx, line in enumerate(notes):
                    txt_line = font_body.render(line, True, (65, 45, 30) if idx != 8 else (150, 20, 20))
                    draw_surf.blit(txt_line, (300, 200 + idx*26))
                    
                # Diary instructions to close
                font_cl = pygame.font.SysFont(KOREAN_FONTS, 15, italic=True)
                cl_lbl = font_cl.render("마우스클릭 혹은 ESC를 눌러 일지 닫기", True, (110, 100, 95))
                draw_surf.blit(cl_lbl, (262 + (500 - cl_lbl.get_width())//2, 600))
                
            elif state == 'MIRROR_ZOOM':
                # Smeared blood zoom on mirror
                dim = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                dim.fill((5, 5, 8, 200))
                draw_surf.blit(dim, (0, 0))
                
                mirror_rect = pygame.Rect(262, 110, 500, 500)
                # Outer heavy wooden frame
                pygame.draw.rect(draw_surf, (30, 20, 15), (252, 100, 520, 520), 0, 16)
                pygame.draw.rect(draw_surf, (15, 10, 8), (256, 104, 512, 512), 4, 16)
                
                # Silver-blue reflective gradient mirror background
                for step in range(500):
                    g_col = (75 + step//12, 80 + step//12, 95 + step//9)
                    pygame.draw.line(draw_surf, g_col, (262, 110 + step), (762, 110 + step))
                    
                # Spooky faint ghost outline in mirror reflection
                ghost_ref = pygame.Surface((500, 500), pygame.SRCALPHA)
                pygame.draw.circle(ghost_ref, (130, 140, 180, 22), (250, 220), 110)
                pygame.draw.circle(ghost_ref, (5, 5, 5, 40), (200, 200), 20)
                pygame.draw.circle(ghost_ref, (5, 5, 5, 40), (300, 200), 20)
                pygame.draw.circle(ghost_ref, (255, 0, 0, 80), (200, 200), 4)
                pygame.draw.circle(ghost_ref, (255, 0, 0, 80), (300, 200), 4)
                draw_surf.blit(ghost_ref, (262, 110))
                
                # Blood drops running down from top frame
                for dx in [290, 420, 580, 710]:
                    d_len = 50 + (dx % 17) * 6
                    pygame.draw.line(draw_surf, (120, 6, 6), (dx, 110), (dx, 110 + d_len), 5)
                    pygame.draw.circle(draw_surf, (80, 4, 4), (dx, 110 + d_len), 6)
                
                # Messy handwritten bloody letters on glass using mirror-reversed character brushes!
                # Since it is a mirror, E=5 becomes 5=E (with each letter mirrored)
                draw_bloody_char(draw_surf, '5', 360, 240, 50, flipped=True)
                draw_bloody_char(draw_surf, '=', 440, 240, 50, flipped=True)
                draw_bloody_char(draw_surf, 'E', 520, 240, 50, flipped=True)
                
                # H=8 becomes 8=H
                draw_bloody_char(draw_surf, '8', 360, 340, 50, flipped=True)
                draw_bloody_char(draw_surf, '=', 440, 340, 50, flipped=True)
                draw_bloody_char(draw_surf, 'H', 520, 340, 50, flipped=True)
                
                # T=3 becomes 3=T
                draw_bloody_char(draw_surf, '3', 360, 440, 50, flipped=True)
                draw_bloody_char(draw_surf, '=', 440, 440, 50, flipped=True)
                draw_bloody_char(draw_surf, 'T', 520, 440, 50, flipped=True)
                
                # Spooky cracks drawing with sharp 3D highlighted depth
                for c_start, c_end, thick in [((262, 110), (762, 610), 3), ((320, 610), (702, 110), 2), ((262, 380), (512, 380), 2)]:
                    pygame.draw.line(draw_surf, (20, 20, 22), c_start, c_end, thick)
                    pygame.draw.line(draw_surf, (220, 225, 235, 75), (c_start[0]+1, c_start[1]+1), (c_end[0]+1, c_end[1]+1), 1)
                
                font_cl = pygame.font.SysFont(KOREAN_FONTS, 15, italic=True)
                cl_lbl = font_cl.render("마우스클릭 혹은 ESC를 눌러 거울 닫기", True, COLOR_TEXT_LOG)
                draw_surf.blit(cl_lbl, (262 + (500 - cl_lbl.get_width())//2, 560))

            # E) Hover Text Tooltip Overlay
            if hover_obj:
                tt_surf = font_tooltip.render(hover_obj.name, True, COLOR_NEON_GREEN)
                # Outer rectangular box label
                box_w = tt_surf.get_width() + 16
                pygame.draw.rect(draw_surf, (15, 12, 22), (mx + 15, my + 15, box_w, 28), 0, 4)
                pygame.draw.rect(draw_surf, COLOR_BLOOD, (mx + 15, my + 15, box_w, 28), 1, 4)
                draw_surf.blit(tt_surf, (mx + 23, my + 20))
                
            if state == 'JUMPSCARE':
                jumpscare.draw(draw_surf, jumpscare_img)

        elif state == 'MENU':
            draw_start_menu(draw_surf, frame_count)
            
        elif state == 'VICTORY':
            draw_victory_screen(draw_surf, frame_count)
            
        elif state == 'DEATH':
            draw_death_screen(draw_surf, frame_count)

        # Draw main compiled scene to active hardware window with screen shake offset blits
        screen.blit(draw_surf, (sh_offset_x, sh_offset_y))
        
        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
