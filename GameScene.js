import Player from '../entities/Player.js';
import GameObject from '../entities/GameObject.js';
import Enemy from '../entities/Enemy.js';
import Bullet from '../entities/Bullet.js';
import Inventory from './Inventory.js';
import HUD from './HUD.js';
import { checkCollision } from '../core/Collision.js';

export default class GameScene {
    constructor(camera, engine) {
        this.camera = camera;
        this.engine = engine;
        this.currentLevel = 1;
        this.inventory = new Inventory();
        this.hud = new HUD(this.inventory);
        this.messageTimer = 0;
        this.announcement = "";
        this.isDead = false; 

        // Lista de balas e projéteis de sucata dos inimigos
        this.bullets = [];
        this.enemyProjectiles = [];

        // Carrega a imagem de fundo da Fase 1
        this.bgImage = new Image();
        this.bgImage.src = 'assets/images/background_city.png';

        // Carrega a imagem de fundo da Fase 2
        this.bgImage2 = new Image();
        this.bgImage2.src = 'assets/images/background_city2.png';

        // Carrega a imagem do Ponto de Ônibus
        this.busStopImage = new Image();
        this.busStopImage.src = 'assets/images/pontodeonibus.png';

        // Carrega as imagens das sucatas (corote, pneu, madeira)
        this.scrapImages = [
            this.loadScrapImage('assets/images/corote.png'),
            this.loadScrapImage('assets/images/pneu.png'),
            this.loadScrapImage('assets/images/madeira.png')
        ];

        this.loadLevel(this.currentLevel);
    }

    loadScrapImage(src) {
        let img = new Image();
        img.src = src;
        return img;
    }

    loadLevel(level) {
        this.player = new Player(100, 380);
        this.isDead = false;
        this.bullets = []; 
        this.enemyProjectiles = []; 

        if (level === 1) {
            // Fase 1 com 10.000 pixels de largura
            this.camera.worldWidth = 10000; 
            
            this.platforms = [
                new GameObject(0, 420, 10000, 50, 'rgba(0, 0, 0, 0)'), 
                // Primeira metade (0 a 5000)
                new GameObject(250, 300, 140, 20, '#4b5563'),
                new GameObject(500, 220, 130, 20, '#4b5563'),
                new GameObject(850, 280, 160, 20, '#6b7280'),
                new GameObject(1120, 200, 140, 20, '#6b7280'),
                new GameObject(1500, 290, 180, 20, '#6b7280'),
                new GameObject(1820, 220, 150, 20, '#4b5563'),
                new GameObject(2100, 160, 140, 20, '#4b5563'),
                new GameObject(2450, 250, 170, 20, '#4b5563'),
                new GameObject(2800, 210, 150, 20, '#374151'),
                new GameObject(3250, 280, 190, 20, '#374151'),
                new GameObject(3650, 190, 160, 20, '#374151'),
                new GameObject(3950, 280, 170, 20, '#6b7280'),
                new GameObject(4300, 220, 180, 20, '#6b7280'),
                new GameObject(4620, 160, 150, 20, '#6b7280'),
                // Segunda metade (5000 a 10000)
                new GameObject(5200, 280, 160, 20, '#4b5563'),
                new GameObject(5600, 200, 150, 20, '#4b5563'),
                new GameObject(6050, 260, 170, 20, '#6b7280'),
                new GameObject(6450, 180, 140, 20, '#6b7280'),
                new GameObject(6900, 250, 180, 20, '#374151'),
                new GameObject(7350, 190, 150, 20, '#374151'),
                new GameObject(7800, 270, 160, 20, '#4b5563'),
                new GameObject(8250, 210, 170, 20, '#4b5563'),
                new GameObject(8700, 160, 150, 20, '#6b7280'),
                new GameObject(9200, 230, 180, 20, '#6b7280'),
                new GameObject(9600, 180, 150, 20, '#374151'),
            ];

            this.enemies = [
                new Enemy(600, 388, 200),
                new Enemy(1400, 388, 250),
                new Enemy(2200, 388, 200),
                new Enemy(3100, 388, 300),
                new Enemy(4100, 388, 250),
                new Enemy(5400, 388, 220),
                new Enemy(6300, 388, 250),
                new Enemy(7200, 388, 300),
                new Enemy(8400, 388, 250),
                new Enemy(9300, 388, 200),
            ];

            this.coins = [
                { x: 300, y: 250, width: 16, height: 16, collected: false },
                { x: 550, y: 170, width: 16, height: 16, collected: false },
                { x: 910, y: 230, width: 16, height: 16, collected: false },
                { x: 1180, y: 150, width: 16, height: 16, collected: false },
                { x: 1560, y: 240, width: 16, height: 16, collected: false },
                { x: 1880, y: 170, width: 16, height: 16, collected: false },
                { x: 2160, y: 110, width: 16, height: 16, collected: false },
                { x: 2520, y: 200, width: 16, height: 16, collected: false },
                { x: 2860, y: 160, width: 16, height: 16, collected: false },
                { x: 3320, y: 230, width: 16, height: 16, collected: false },
                { x: 3720, y: 140, width: 16, height: 16, collected: false },
                { x: 4020, y: 230, width: 16, height: 16, collected: false },
                { x: 4360, y: 170, width: 16, height: 16, collected: false },
                { x: 4680, y: 110, width: 16, height: 16, collected: false },
                { x: 5260, y: 230, width: 16, height: 16, collected: false },
                { x: 5660, y: 150, width: 16, height: 16, collected: false },
                { x: 6110, y: 210, width: 16, height: 16, collected: false },
                { x: 6510, y: 130, width: 16, height: 16, collected: false },
                { x: 6960, y: 200, width: 16, height: 16, collected: false },
                { x: 7410, y: 140, width: 16, height: 16, collected: false },
                { x: 7860, y: 220, width: 16, height: 16, collected: false },
                { x: 8310, y: 160, width: 16, height: 16, collected: false },
                { x: 8760, y: 110, width: 16, height: 16, collected: false },
                { x: 9260, y: 180, width: 16, height: 16, collected: false },
                { x: 9660, y: 130, width: 16, height: 16, collected: false },
            ];
            
            this.busStop = { x: 9830, y: 300, width: 80, height: 120 };

        } else if (level === 2) {
            // Fase 2 expandida com 10.000 pixels, cheia de plataformas, inimigos e moedas
            this.camera.worldWidth = 10000; 
            
            this.platforms = [
                new GameObject(0, 420, 10000, 50, 'rgba(0, 0, 0, 0)'),
                // Primeira metade da Fase 2
                new GameObject(300, 310, 150, 20, '#047857'),
                new GameObject(650, 240, 160, 20, '#047857'),
                new GameObject(1000, 300, 180, 20, '#065f46'),
                new GameObject(1350, 220, 150, 20, '#065f46'),
                new GameObject(1750, 280, 170, 20, '#047857'),
                new GameObject(2100, 200, 160, 20, '#047857'),
                new GameObject(2500, 270, 190, 20, '#065f46'),
                new GameObject(2900, 190, 150, 20, '#065f46'),
                new GameObject(3300, 260, 170, 20, '#047857'),
                new GameObject(3700, 210, 160, 20, '#047857'),
                new GameObject(4150, 280, 180, 20, '#065f46'),
                new GameObject(4600, 190, 150, 20, '#065f46'),
                // Segunda metade da Fase 2
                new GameObject(5250, 270, 160, 20, '#047857'),
                new GameObject(5650, 200, 170, 20, '#047857'),
                new GameObject(6100, 280, 150, 20, '#065f46'),
                new GameObject(6500, 190, 180, 20, '#065f46'),
                new GameObject(6950, 260, 160, 20, '#047857'),
                new GameObject(7400, 210, 170, 20, '#047857'),
                new GameObject(7850, 280, 150, 20, '#065f46'),
                new GameObject(8300, 190, 180, 20, '#065f46'),
                new GameObject(8750, 260, 160, 20, '#047857'),
                new GameObject(9200, 200, 170, 20, '#047857'),
                new GameObject(9650, 170, 150, 20, '#065f46'),
            ];

            this.enemies = [
                new Enemy(500, 388, 200),
                new Enemy(1200, 388, 250),
                new Enemy(1900, 388, 220),
                new Enemy(2700, 388, 300),
                new Enemy(3500, 388, 250),
                new Enemy(4400, 388, 280),
                new Enemy(5400, 388, 200),
                new Enemy(6300, 388, 260),
                new Enemy(7100, 388, 300),
                new Enemy(8100, 388, 250),
                new Enemy(9000, 388, 220),
                new Enemy(9500, 388, 200),
            ];

            this.coins = [
                { x: 350, y: 260, width: 16, height: 16, collected: false },
                { x: 700, y: 190, width: 16, height: 16, collected: false },
                { x: 1060, y: 250, width: 16, height: 16, collected: false },
                { x: 1410, y: 170, width: 16, height: 16, collected: false },
                { x: 1810, y: 230, width: 16, height: 16, collected: false },
                { x: 2160, y: 150, width: 16, height: 16, collected: false },
                { x: 2560, y: 220, width: 16, height: 16, collected: false },
                { x: 2960, y: 140, width: 16, height: 16, collected: false },
                { x: 3360, y: 210, width: 16, height: 16, collected: false },
                { x: 3760, y: 160, width: 16, height: 16, collected: false },
                { x: 4210, y: 230, width: 16, height: 16, collected: false },
                { x: 4660, y: 140, width: 16, height: 16, collected: false },
                // Moedas na segunda metade da Fase 2
                { x: 5310, y: 220, width: 16, height: 16, collected: false },
                { x: 5710, y: 150, width: 16, height: 16, collected: false },
                { x: 6160, y: 230, width: 16, height: 16, collected: false },
                { x: 6560, y: 140, width: 16, height: 16, collected: false },
                { x: 7010, y: 210, width: 16, height: 16, collected: false },
                { x: 7460, y: 160, width: 16, height: 16, collected: false },
                { x: 7910, y: 230, width: 16, height: 16, collected: false },
                { x: 8360, y: 140, width: 16, height: 16, collected: false },
                { x: 8810, y: 210, width: 16, height: 16, collected: false },
                { x: 9260, y: 150, width: 16, height: 16, collected: false },
                { x: 9710, y: 120, width: 16, height: 16, collected: false },
            ];

            this.busStop = { x: 9830, y: 300, width: 80, height: 120 };
        }

        this.showAnnouncement(`Bem-vindo à Fase ${level} - Metrópole!`);
    }

    showAnnouncement(text) {
        this.announcement = text;
        this.messageTimer = 3.0;
    }

    update(dt, input) {
        if (input.isPressed('Escape')) {
            if (this.engine) {
                this.engine.changeScene('menu');
            }
            return;
        }

        this.player.update(dt, input, this.platforms);
        this.camera.follow(this.player);

        if (this.messageTimer > 0) this.messageTimer -= dt;

        // --- SISTEMA DE TIRO ---
        if (this.player.bulletToSpawn) {
            this.bullets.push(new Bullet(
                this.player.bulletToSpawn.x,
                this.player.bulletToSpawn.y,
                this.player.bulletToSpawn.direction
            ));

            if (this.engine && this.engine.audio) {
                this.engine.audio.playSFX('tiro');
            }

            this.player.bulletToSpawn = null; 
        }

        // --- ATUALIZAR E COLISÃO DAS BALAS ---
        for (let i = this.bullets.length - 1; i >= 0; i--) {
            let bullet = this.bullets[i];
            bullet.update(dt, this.platforms);

            for (let enemy of this.enemies) {
                if (enemy.isAlive && !enemy.isDying && checkCollision(bullet, enemy)) {
                    enemy.takeDamage(1); 
                    bullet.active = false; 

                    if (!enemy.isAlive) {
                        this.inventory.score += 150; 
                    }
                    break;
                }
            }

            if (!bullet.active) {
                this.bullets.splice(i, 1);
            }
        }

        // --- ATUALIZAR PROJÉTEIS DE SUCATA ---
        for (let i = this.enemyProjectiles.length - 1; i >= 0; i--) {
            let scrap = this.enemyProjectiles[i];
            scrap.x += scrap.vx * dt;

            if (!this.isDead && checkCollision(scrap, this.player)) {
                const isGameOver = this.player.takeHit(this.inventory);
                if (isGameOver) {
                    this.handlePlayerDeath();
                }
                this.enemyProjectiles.splice(i, 1);
                continue;
            }

            if (scrap.x < this.camera.x - 100 || scrap.x > this.camera.x + 1200) {
                this.enemyProjectiles.splice(i, 1);
            }
        }

        // --- ATUALIZAR INIMIGOS ---
        for (let enemy of this.enemies) {
            enemy.update(dt, this.player.x, this.player.y);

            if (enemy.scrapToSpawn) {
                this.enemyProjectiles.push(enemy.scrapToSpawn);

                if (this.engine && this.engine.audio) {
                    if (enemy.scrapToSpawn.imageIndex === 0) {
                        this.engine.audio.playSFX('voz_garrafada');
                    } else if (enemy.scrapToSpawn.imageIndex === 1) {
                        this.engine.audio.playSFX('voz_pneu');
                    } else if (enemy.scrapToSpawn.imageIndex === 2) {
                        this.engine.audio.playSFX('voz_madeira');
                    }
                }

                enemy.scrapToSpawn = null;
            }

            if (enemy.isAlive && !enemy.isDying && checkCollision(this.player, enemy)) {
                if (this.player.vy > 0 && this.player.y + this.player.height - enemy.y < 16) {
                    enemy.isAlive = false;
                    this.player.vy = -350; 
                    this.inventory.score += 100;
                } else if (!this.isDead) {
                    const isGameOver = this.player.takeHit(this.inventory);
                    if (isGameOver) {
                        this.handlePlayerDeath();
                    }
                }
            }
        }

        if (this.player.y > 500 && !this.isDead) {
            this.handlePlayerDeath();
        }

        // --- COLETAR MOEDAS ---
        for (let coin of this.coins) {
            if (!coin.collected && checkCollision(this.player, coin)) {
                coin.collected = true;
                this.inventory.addCoins(1);
                
                if (this.engine && this.engine.audio) {
                    this.engine.audio.playSFX('coin');
                }
            }
        }

        // --- VERIFICAR CHEGADA AO PONTO DE ÔNIBUS ---
        if (this.busStop && checkCollision(this.player, this.busStop)) {
            let allCoinsCollected = this.coins.every(coin => coin.collected);
            let allEnemiesDefeated = this.enemies.every(enemy => !enemy.isAlive);

            if (allCoinsCollected && allEnemiesDefeated) {
                this.currentLevel++;
                if (this.currentLevel > 2) {
                    this.showAnnouncement('Parabéns! Jogo Concluído!');
                    setTimeout(() => {
                        if (this.engine) this.engine.changeScene('menu');
                    }, 2500);
                    this.currentLevel = 1;
                    this.inventory.coins = 0;
                    this.inventory.score = 0;
                    this.inventory.lives = 3;
                } else {
                    this.loadLevel(this.currentLevel);
                }
            } else {
                if (this.messageTimer <= 0) {
                    let aviso = "Falta: ";
                    if (!allCoinsCollected && !allEnemiesDefeated) {
                        aviso += "Coletar moedas e derrotar inimigos!";
                    } else if (!allCoinsCollected) {
                        aviso += "Coletar todas as moedas!";
                    } else {
                        aviso += "Derrotar todos os inimigos!";
                    }
                    this.showAnnouncement(aviso);
                }
            }
        }
    }

    handlePlayerDeath() {
        this.isDead = true;
        this.inventory.lives--;
        
        if (this.inventory.lives <= 0) {
            this.showAnnouncement('GAME OVER');
            setTimeout(() => {
                if (this.engine) {
                    this.engine.changeScene('menu');
                }
            }, 2000);
        } else {
            this.showAnnouncement('Atingido! Perdeu uma vida.');
            this.player = new Player(100, 380);
            this.isDead = false;
        }
    }

    render(ctx, canvas) {
        // --- RENDERIZAR FUNDO CONFORME A FASE ---
        let bgX = -this.camera.x * 0.4;
        
        if (this.currentLevel === 1 && this.bgImage && this.bgImage.complete && this.bgImage.naturalWidth !== 0) {
            ctx.drawImage(this.bgImage, bgX, 0, this.camera.worldWidth, canvas.height);
        } else if (this.currentLevel === 2 && this.bgImage2 && this.bgImage2.complete && this.bgImage2.naturalWidth !== 0) {
            ctx.drawImage(this.bgImage2, bgX, 0, this.camera.worldWidth, canvas.height);
        } else {
            ctx.fillStyle = this.currentLevel === 1 ? '#0f172a' : '#022c22';
            ctx.fillRect(0, 0, canvas.width, canvas.height);
        }

        for (let p of this.platforms) p.draw(ctx, this.camera);
        for (let enemy of this.enemies) enemy.draw(ctx, this.camera);
        
        for (let bullet of this.bullets) {
            bullet.draw(ctx, this.camera);
        }

        // --- DESENHAR O PONTO DE ÔNIBUS ---
        if (this.busStop) {
            ctx.save();
            ctx.imageSmoothingEnabled = false;
            if (this.busStopImage && this.busStopImage.complete && this.busStopImage.naturalWidth !== 0) {
                ctx.drawImage(
                    this.busStopImage,
                    this.busStop.x - this.camera.x,
                    this.busStop.y - this.camera.y,
                    this.busStop.width,
                    this.busStop.height
                );
            } else {
                ctx.fillStyle = '#1e3a8a';
                ctx.fillRect(this.busStop.x - this.camera.x, this.busStop.y - this.camera.y, this.busStop.width, this.busStop.height);
            }
            ctx.restore();
        }

        // --- DESENHAR OS PROJÉTEIS DE SUCATA ---
        for (let scrap of this.enemyProjectiles) {
            ctx.save();
            ctx.imageSmoothingEnabled = false;
            let currentScrapImg = this.scrapImages[scrap.imageIndex];

            if (currentScrapImg && currentScrapImg.complete && currentScrapImg.naturalWidth !== 0) {
                ctx.drawImage(
                    currentScrapImg,
                    scrap.x - this.camera.x,
                    scrap.y - this.camera.y,
                    scrap.width,
                    scrap.height
                );
            } else {
                ctx.fillStyle = '#78716c';
                ctx.fillRect(scrap.x - this.camera.x, scrap.y - this.camera.y, scrap.width, scrap.height);
            }
            ctx.restore();
        }

        for (let coin of this.coins) {
            if (!coin.collected) {
                ctx.fillStyle = '#fbbf24';
                ctx.beginPath();
                ctx.arc(coin.x + coin.width/2 - this.camera.x, coin.y + coin.height/2 - this.camera.y, coin.width/2, 0, Math.PI * 2);
                ctx.fill();
                ctx.strokeStyle = '#d97706';
                ctx.lineWidth = 2;
                ctx.stroke();
            }
        }

        this.player.draw(ctx, this.camera);
        this.hud.render(ctx, canvas);

        if (this.messageTimer > 0) {
            ctx.fillStyle = 'rgba(0, 0, 0, 0.75)';
            ctx.fillRect(canvas.width / 2 - 160, 50, 320, 50);
            ctx.strokeStyle = '#38bdf8';
            ctx.lineWidth = 2;
            ctx.strokeRect(canvas.width / 2 - 160, 50, 320, 50);

            ctx.fillStyle = '#ffffff';
            ctx.font = 'bold 16px sans-serif';
            ctx.textAlign = 'center';
            ctx.fillText(this.announcement, canvas.width / 2, 82);
            ctx.textAlign = 'start';
        }
    }
}