import * as vscode from 'vscode';
import * as fs from 'fs';
import * as path from 'path';

export function activate(context: vscode.ExtensionContext) {
    console.log('Pygame Dev Helper is now active!');

    // Command: Create New Pygame Project
    let createProject = vscode.commands.registerCommand('pygame-dev-helper.createProject', async () => {
        const projectName = await vscode.window.showInputBox({
            prompt: 'Enter project name',
            placeHolder: 'my-pygame-game'
        });

        if (!projectName) {
            return;
        }

        const workspaceFolders = vscode.workspace.workspaceFolders;
        if (!workspaceFolders) {
            vscode.window.showErrorMessage('Please open a folder first');
            return;
        }

        const projectPath = path.join(workspaceFolders[0].uri.fsPath, projectName);
        
        try {
            fs.mkdirSync(projectPath);
            fs.mkdirSync(path.join(projectPath, 'assets'));
            fs.mkdirSync(path.join(projectPath, 'assets', 'images'));
            fs.mkdirSync(path.join(projectPath, 'assets', 'sounds'));

            // Create main.py
            const mainTemplate = getMainTemplate(projectName);
            fs.writeFileSync(path.join(projectPath, 'main.py'), mainTemplate);

            // Create README.md
            const readmeTemplate = getReadmeTemplate(projectName);
            fs.writeFileSync(path.join(projectPath, 'README.md'), readmeTemplate);

            // Create requirements.txt
            fs.writeFileSync(path.join(projectPath, 'requirements.txt'), 'pygame>=2.5.0\n');

            vscode.window.showInformationMessage(`Pygame project "${projectName}" created! 🎮`);
            
            // Open main.py
            const mainFile = vscode.Uri.file(path.join(projectPath, 'main.py'));
            vscode.window.showTextDocument(mainFile);
        } catch (error) {
            vscode.window.showErrorMessage(`Error creating project: ${error}`);
        }
    });

    // Command: Create Sprite Class
    let createSprite = vscode.commands.registerCommand('pygame-dev-helper.createSprite', async () => {
        const spriteName = await vscode.window.showInputBox({
            prompt: 'Enter sprite class name',
            placeHolder: 'Player'
        });

        if (!spriteName) {
            return;
        }

        const editor = vscode.window.activeTextEditor;
        if (!editor) {
            return;
        }

        const spriteTemplate = getSpriteTemplate(spriteName);
        editor.edit(editBuilder => {
            editBuilder.insert(editor.selection.active, spriteTemplate);
        });

        vscode.window.showInformationMessage(`Sprite class "${spriteName}" created! 🚀`);
    });

    // Command: Run Game
    let runGame = vscode.commands.registerCommand('pygame-dev-helper.runGame', () => {
        const terminal = vscode.window.createTerminal('Pygame');
        terminal.show();
        terminal.sendText('python3 main.py');
    });

    context.subscriptions.push(createProject, createSprite, runGame);
}

function getMainTemplate(projectName: string): string {
    return `"""
${projectName} - A Pygame project
Created with Pygame Dev Helper
"""

import pygame
import sys

# Initialize Pygame
pygame.init()

# Constants
WIDTH, HEIGHT = 800, 600
FPS = 60

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (0, 100, 255)

# Create screen
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption('${projectName}')
clock = pygame.time.Clock()


class Player(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((40, 40))
        self.image.fill(BLUE)
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.centery = y
        self.speed = 5

    def update(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.rect.x -= self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.rect.x += self.speed
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.rect.y -= self.speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.rect.y += self.speed


def main():
    # Create sprites
    all_sprites = pygame.sprite.Group()
    player = Player(WIDTH // 2, HEIGHT // 2)
    all_sprites.add(player)

    # Game loop
    running = True
    while running:
        clock.tick(FPS)

        # Handle events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        # Update
        all_sprites.update()

        # Draw
        screen.fill(BLACK)
        all_sprites.draw(screen)
        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
`;
}

function getReadmeTemplate(projectName: string): string {
    return `# ${projectName}

A game created with Pygame 🎮

## Installation

\`\`\`bash
pip install -r requirements.txt
\`\`\`

## How to Run

\`\`\`bash
python3 main.py
\`\`\`

## Controls

- WASD / Arrow Keys - Move
- ESC - Exit

## Created with

- Pygame Dev Helper VSCode Extension
- Python + Pygame
`;
}

function getSpriteTemplate(name: string): string {
    return `
class ${name}(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((50, 50))
        self.image.fill((255, 255, 255))
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.speed = 5

    def update(self):
        # Add sprite behavior here
        pass
`;
}

export function deactivate() {}
