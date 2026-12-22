import pygame
import sys

from config import WIDTH, HEIGHT, FPS, GAME_TITLE, theme, toggle_theme

from screens.menu import MenuScreen
from screens.scheduler import SchedulerScreen
from screens.simulation import SimulationScreen
from screens.results import ResultsScreen
from screens.free_simulation import FreeSimulationScreen
from screens.learning import LearningScreen
from screens.campaign import CampaignScreen

from game.progress import save_mission_result
from game.missions import evaluate_mission
from game.sound import sound
from screens.ui import draw_sound_toggle, draw_theme_toggle


def main():

    pygame.mixer.pre_init(44100, -16, 2, 512)
    pygame.init()
    sound.init()

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption(GAME_TITLE)

    clock = pygame.time.Clock()
    sound_toggle_rect = pygame.Rect(WIDTH - 68, 22, 38, 38)
    theme_toggle_rect = pygame.Rect(WIDTH - 114, 22, 38, 38)

    menu = MenuScreen()

    campaign_screen = None
    scheduler_screen = None
    free_screen = None
    simulation_screen = None
    simulation_return_screen = None

    current_screen = menu

    running = True

    while running:

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False
                continue

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if sound_toggle_rect.collidepoint(event.pos):
                    sound.toggle_mute()
                    continue
                if theme_toggle_rect.collidepoint(event.pos):
                    toggle_theme()
                    sound.play("toggle")
                    continue

            if event.type == pygame.KEYDOWN:
                # Ignore global shortcuts while typing inside a text field.
                if not getattr(current_screen, "focused", None):
                    if event.key == pygame.K_m:
                        sound.toggle_mute()
                        continue
                    if event.key == pygame.K_t:
                        toggle_theme()
                        sound.play("toggle")
                        continue

            result = current_screen.handle_event(event)

            if result == "EXIT":
                sound.play("click")
                running = False

            elif result == "MENU":
                sound.play("click")
                current_screen = menu

            elif result == "CAREER":
                sound.play("click")
                campaign_screen = CampaignScreen()
                current_screen = campaign_screen

            elif result == "START_MISSION":
                sound.play("start")
                mission = campaign_screen.selected_mission

                scheduler_screen = SchedulerScreen()

                scheduler_screen.processes = mission["processes"]
                scheduler_screen.algorithm = mission["algorithm"]
                scheduler_screen.mission = mission

                if "quantum" in mission:
                    scheduler_screen.quantum = mission["quantum"]

                current_screen = scheduler_screen

            elif result == "FREE":
                sound.play("click")
                free_screen = FreeSimulationScreen()
                current_screen = free_screen

            elif result == "LEARNING":
                sound.play("click")
                current_screen = LearningScreen()

            elif result == "SIMULATION":
                sound.play("start")
                simulation_return_screen = scheduler_screen

                simulation_screen = SimulationScreen(
                    scheduler_screen.processes,
                    scheduler_screen.result
                )

                current_screen = simulation_screen

            elif result == "FREE_SIMULATION_READY":
                sound.play("start")
                simulation_return_screen = free_screen

                simulation_screen = SimulationScreen(
                    free_screen.processes,
                    free_screen.result
                )

                current_screen = simulation_screen

            elif result == "SCHEDULER":
                sound.play("click")
                current_screen = simulation_return_screen

            elif result == "RESULTS":
                sound.play("select")
                mission = getattr(
                    simulation_return_screen,
                    "mission",
                    None
                )

                if mission is not None:

                    stars = evaluate_mission(
                        mission,
                        simulation_screen.result["metrics"]
                    )

                    waiting = simulation_screen.result[
                        "metrics"
                    ]["average_waiting_time"]

                    save_mission_result(
                        mission["id"],
                        stars,
                        waiting
                    )

                current_screen = ResultsScreen(
                    simulation_screen.processes,
                    simulation_screen.result
                )

        dt = clock.tick(FPS) / 1000.0

        if hasattr(current_screen, "update"):
            current_screen.update(dt)

        current_screen.draw(screen)
        draw_theme_toggle(screen, theme_toggle_rect, is_dark=theme.is_dark)
        draw_sound_toggle(screen, sound_toggle_rect, muted=sound.muted)

        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()