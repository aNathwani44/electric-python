#!/usr/bin/env python3
"""
🪐 Interactive Visual Solar System Simulator 🪐
A beautiful graphical representation of the solar system with mouse interactions!
"""

import pygame
import math
from dataclasses import dataclass
from typing import List, Tuple


@dataclass
class Planet:
    """Represents a planet orbiting the sun."""
    name: str
    color: Tuple[int, int, int]
    size: float  # Relative size
    distance: float  # Distance from sun (AU)
    orbital_speed: float  # Orbital speed (degrees per frame)
    angle: float = 0.0  # Current angle in orbit
    
    def update(self, speed_multiplier: float = 1.0) -> None:
        """Update planet's orbital position."""
        self.angle += self.orbital_speed * speed_multiplier
        self.angle %= 360
    
    def get_position(self, center_x: float, center_y: float, scale: float) -> Tuple[float, float]:
        """Get screen coordinates for this planet."""
        rad = math.radians(self.angle)
        x = center_x + self.distance * scale * math.cos(rad)
        y = center_y + self.distance * scale * math.sin(rad)
        return x, y


class SolarSystemSimulator:
    """Graphical solar system simulator using Pygame."""
    
    def __init__(self, width: int = 1200, height: int = 900):
        pygame.init()
        self.width = width
        self.height = height
        self.screen = pygame.display.set_mode((width, height))
        pygame.display.set_caption("🪐 Interactive Solar System Simulator 🪐")
        
        self.clock = pygame.time.Clock()
        self.font_small = pygame.font.Font(None, 24)
        self.font_medium = pygame.font.Font(None, 32)
        self.font_large = pygame.font.Font(None, 48)
        
        self.planets: List[Planet] = [
            Planet("Mercury", (169, 169, 169), 0.38, 0.39, 4.1),      # Gray
            Planet("Venus", (255, 215, 0), 0.95, 0.72, 1.6),          # Gold
            Planet("Earth", (30, 144, 255), 1.0, 1.0, 1.0),           # Dodger Blue
            Planet("Mars", (220, 20, 60), 0.53, 1.52, 0.53),          # Crimson
            Planet("Jupiter", (255, 165, 0), 11.2, 5.2, 0.085),       # Orange
            Planet("Saturn", (210, 180, 140), 9.5, 9.54, 0.034),      # Tan
            Planet("Uranus", (0, 206, 209), 4.0, 19.2, 0.012),        # Dark Turquoise
            Planet("Neptune", (0, 0, 255), 3.88, 30.1, 0.006),        # Blue
        ]
        
        self.frame_count = 0
        self.speed = 1.0
        self.paused = False
        self.zoom = 20  # Scale factor
        self.center_x = width // 2
        self.center_y = height // 2
        self.show_trails = False
        self.trails = {planet.name: [] for planet in self.planets}
        self.max_trail_length = 500
    
    def update(self) -> None:
        """Update all planets."""
        if not self.paused:
            for planet in self.planets:
                planet.update(self.speed)
                
                # Store trail positions
                pos = planet.get_position(self.center_x, self.center_y, self.zoom)
                self.trails[planet.name].append(pos)
                if len(self.trails[planet.name]) > self.max_trail_length:
                    self.trails[planet.name].pop(0)
            
            self.frame_count += 1
    
    def handle_events(self) -> bool:
        """Handle pygame events. Returns False if user wants to quit."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    self.paused = not self.paused
                elif event.key == pygame.K_EQUALS or event.key == pygame.K_PLUS:
                    self.zoom = min(60, self.zoom + 2)
                elif event.key == pygame.K_MINUS:
                    self.zoom = max(5, self.zoom - 2)
                elif event.key == pygame.K_UP:
                    self.speed = min(5.0, self.speed + 0.5)
                elif event.key == pygame.K_DOWN:
                    self.speed = max(0.1, self.speed - 0.5)
                elif event.key == pygame.K_t:
                    self.show_trails = not self.show_trails
                elif event.key == pygame.K_r:
                    self.__init__(self.width, self.height)
                elif event.key == pygame.K_q or event.key == pygame.K_ESCAPE:
                    return False
            
            elif event.type == pygame.MOUSEBUTTONDOWN:
                # Zoom with mouse wheel
                if event.button == 4:  # Scroll up
                    self.zoom = min(60, self.zoom + 2)
                elif event.button == 5:  # Scroll down
                    self.zoom = max(5, self.zoom - 2)
        
        return True
    
    def render(self) -> None:
        """Render the solar system to the screen."""
        # Clear screen with dark space background
        self.screen.fill((10, 10, 30))
        
        # Draw orbital paths
        for planet in self.planets:
            radius = int(planet.distance * self.zoom)
            if radius > 5:
                pygame.draw.circle(self.screen, (60, 60, 80), 
                                 (int(self.center_x), int(self.center_y)), 
                                 radius, 1)
        
        # Draw trails if enabled
        if self.show_trails:
            for planet in self.planets:
                if len(self.trails[planet.name]) > 1:
                    points = self.trails[planet.name]
                    if len(points) > 1:
                        pygame.draw.lines(self.screen, planet.color, points, 1)
        
        # Draw sun at center
        sun_size = int(20 * math.sqrt(self.zoom / 20))
        pygame.draw.circle(self.screen, (255, 255, 0), 
                          (int(self.center_x), int(self.center_y)), sun_size)
        pygame.draw.circle(self.screen, (255, 200, 0), 
                          (int(self.center_x), int(self.center_y)), sun_size + 5, 2)
        
        # Draw planets
        for planet in self.planets:
            x, y = planet.get_position(self.center_x, self.center_y, self.zoom)
            size = max(3, int(planet.size * math.sqrt(self.zoom / 10)))
            
            pygame.draw.circle(self.screen, planet.color, (int(x), int(y)), size)
            
            # Draw glow effect for inner planets
            if planet.distance < 3:
                pygame.draw.circle(self.screen, planet.color, (int(x), int(y)), size + 2, 1)
        
        # Draw labels and info
        self._draw_ui()
    
    def _draw_ui(self) -> None:
        """Draw UI elements on screen."""
        # Status line
        status = "PAUSED ⏸️" if self.paused else "RUNNING ▶️"
        status_text = self.font_medium.render(
            f"Status: {status}  Speed: {self.speed:.1f}x  Zoom: {self.zoom}x  Frame: {self.frame_count}",
            True, (200, 200, 200)
        )
        self.screen.blit(status_text, (10, 10))
        
        # Planet info
        info_y = 50
        for planet in self.planets:
            angle = planet.angle % 360
            info = f"{planet.name:10s} - Angle: {angle:6.1f}°"
            text = self.font_small.render(info, True, planet.color)
            self.screen.blit(text, (10, info_y))
            info_y += 25
        
        # Controls
        controls_y = self.height - 150
        controls = [
            "CONTROLS:",
            "SPACE - Pause/Resume",
            "+/- - Zoom In/Out",
            "↑/↓ - Speed Up/Down",
            "T - Toggle Trails",
            "R - Reset",
            "Q/ESC - Quit"
        ]
        
        for i, control in enumerate(controls):
            text = self.font_small.render(control, True, (150, 150, 200))
            self.screen.blit(text, (10, controls_y + i * 20))
        
        pygame.display.flip()
    
    def run(self) -> None:
        """Main simulation loop."""
        running = True
        while running:
            running = self.handle_events()
            self.update()
            self.render()
            self.clock.tick(60)  # 60 FPS
        
        pygame.quit()
        print("👋 Thanks for exploring the solar system!")


def main():
    """Main entry point."""
    simulator = SolarSystemSimulator()
    simulator.run()


if __name__ == "__main__":
    main()
