# Import libraries
import pygame
import random

# Initialize Pygame and Sound Mixer
pygame.init()
pygame.mixer.init()

# Set up the game screen dimensions
WIDTH, HEIGHT = 1000, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Firewall Defender")

# Load and resize background and icons
bg = pygame.transform.scale(pygame.image.load('background.png'), (WIDTH, HEIGHT))
player_img = pygame.transform.scale(pygame.image.load('player_icon.png'), (60, 60))
img_safe = pygame.transform.scale(pygame.image.load('safe_icon.png'), (40, 40))
img_virus = pygame.transform.scale(pygame.image.load('virus_icon.png'), (40, 40))
img_unknown = pygame.transform.scale(pygame.image.load('unknown_icon.png'), (40, 40))
game_over_bg = pygame.transform.scale(pygame.image.load('game_over_screen.png'), (WIDTH, HEIGHT))

# List of packets for random selection
packet_choices = [img_safe, img_virus, img_unknown]

#Player Setup
# Set player starting position
player_x = WIDTH // 2
player_y = HEIGHT - 80
player_rect = pygame.Rect(player_x, player_y, 60, 60)

# Game Variables
packets = []  # List to store active packets
score = 0
lives = 5

# Fonts
font = pygame.font.SysFont('Arial', 24)
score_font_final = pygame.font.SysFont('Consolas', 50, bold=True)
score_color_final = (0, 255, 255)

# Load High Score from file
try:
    with open("highscore.txt", "r") as f:
        high_score = int(f.read())
except:
    high_score = 0  # If file doesn't exist

# Load Sounds
virus_sound = pygame.mixer.Sound('virus_alert.wav')
safe_sound = pygame.mixer.Sound('safe_sound.wav')
game_over_sound = pygame.mixer.Sound('game_over.wav')

# Start Background Music (-1)(Loop forever)
pygame.mixer.music.load('background.wav')
pygame.mixer.music.play(-1)

running = True
clock = pygame.time.Clock()

# Main Game Loop
while running:
    # Draw background and player
    screen.blit(bg, (0, 0))
    screen.blit(player_img, player_rect)

    # Check for events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            # Save high score before closing
            with open('highscore.txt', 'w') as f:
                f.write(str(high_score))
            running = False

    # Player Movement Logic
    keys = pygame.key.get_pressed()

    # Move Left (Left Arrow or 'A') & Prevent going off-screen
    if (keys[pygame.K_LEFT] or keys[pygame.K_a]) and player_rect.x > 0:
        player_rect.x -= 5

    # Move Right (Right Arrow or 'D')
    if (keys[pygame.K_RIGHT] or keys[pygame.K_d]) and player_rect.x < WIDTH - 60:
        player_rect.x += 5

    # Spawning Packets
    # Randomly create a new packet
    if random.randint(1, 30) == 1:
        x_pos = random.randint(0, WIDTH - 40)  # Position of packet before falling
        pkt_rect = pygame.Rect(x_pos, -40, 40, 40)  # Start above screen
        chosen_img = random.choice(packet_choices)
        packets.append([pkt_rect, chosen_img])

    # Move Packets & Check Collisions
    for pkt in packets[:]: # : use for copy of list
        pkt[0].y += 4  # Move packet down
        screen.blit(pkt[1], pkt[0])  # Draw packet

        # Check if player touches the packet
        if pkt[0].colliderect(player_rect):

            if pkt[1] == img_safe:  # Safe packet caught
                score += 1
                safe_sound.play()

            elif pkt[1] == img_virus:  # Virus caught
                lives -= 1
                if lives > 1:
                    virus_sound.play()

            else:  # Unknown packet (50% chance Good or Bad)
                if random.randint(0, 1) == 1:
                    score += 1
                    safe_sound.play()
                else: #S
                    lives -= 1
                    if lives > 1:
                        virus_sound.play()

            packets.remove(pkt)  # Remove packet after collision

        else:
            # Remove packet if it goes off the bottom of the screen
            if pkt[0].y > HEIGHT:
                packets.remove(pkt)

    # Update High Score
    if score > high_score:
        high_score = score

    # Display Score & Lives
    score_text = font.render(f"Score: {score}", True, (255, 255, 255))
    lives_text = font.render(f"Lives: {lives}", True, (255, 255, 255))
    high_score_text = font.render(f"High Score: {high_score}", True, (255, 255, 255))

    screen.blit(high_score_text, (200, 20))
    screen.blit(score_text, (20, 20))
    screen.blit(lives_text, (20, 50))

    #  Game Over Logic
    if lives <= 0:
        pygame.mixer.music.stop()
        game_over_sound.play()
        screen.blit(game_over_bg, (0, 0))  # Show Game Over Screen

        # Render final scores
        final_score_text = score_font_final.render(str(score), True, score_color_final)
        final_high_score_text = score_font_final.render(str(high_score), True, score_color_final)

        # Display final scores in the center
        screen.blit(final_score_text, (WIDTH // 2 + 40, HEIGHT // 2 - 38))
        screen.blit(final_high_score_text, (WIDTH // 2 + 40, HEIGHT // 2 + 23))
        pygame.display.update()

        # Wait for user input
        waiting = True
        while waiting:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                    waiting = False

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:  # Restart Game
                        score = 0
                        lives = 5
                        packets.clear()
                        player_rect.x = WIDTH // 2
                        pygame.mixer.music.load('background.wav')
                        pygame.mixer.music.play(-1)
                        waiting = False

                    if event.key == pygame.K_q:  # Quit Game
                        running = False
                        waiting = False
        continue

    pygame.display.flip()  # Refresh screen
    clock.tick(60)  # Set FPS to 60

# Save high score on exit
with open("highscore.txt", "w") as f:
    f.write(str(high_score))

pygame.quit()