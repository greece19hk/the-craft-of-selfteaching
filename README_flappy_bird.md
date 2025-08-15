# Flappy Bird Game

A simple Flappy Bird game implemented in Python using Pygame.

## Features

- Classic Flappy Bird gameplay mechanics
- Bird physics with gravity and flapping
- Randomly generated pipe obstacles
- Score tracking
- Game over and restart functionality
- Simple but attractive graphics

## Installation

1. Make sure you have Python 3.6+ installed on your system.

2. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

   Or install pygame directly:
   ```bash
   pip install pygame
   ```

## How to Play

1. Run the game:
   ```bash
   python flappy_bird.py
   ```

2. Game Controls:
   - **SPACE**: Start the game / Make the bird flap / Restart after game over
   - **Close window**: Quit the game

3. Game Rules:
   - Press SPACE to make the bird flap upward
   - Navigate through the gaps in the pipes
   - Avoid hitting the pipes, ground, or ceiling
   - Try to get the highest score possible!

## Game Mechanics

- **Bird Physics**: The bird is affected by gravity and can flap upward
- **Pipe Generation**: Pipes are randomly generated with varying gap positions
- **Scoring**: Score increases when you successfully pass through a pipe
- **Collision Detection**: Game ends when the bird hits any obstacle

## File Structure

- `flappy_bird.py`: Main game file containing all game logic
- `requirements.txt`: Python dependencies
- `README_flappy_bird.md`: This readme file

## Requirements

- Python 3.6+
- Pygame 2.5.2

Enjoy playing Flappy Bird! 🐦