import { checkCollision } from '../core/Collision.js';

export default class Enemy {
    constructor(x, y, patrolDistance = 150) {
        this.width = 120;  
        this.height = 90; 
        this.originalHeight = 90;
        
        this.x = x;
        this.y = y - (this.height - 48); 
        
        this.startX = this.x;
        this.minX = this.x;
        this.maxX = this.x + patrolDistance;
        this.speed = 60; 
        this.direction = 1; // 1 = direita, -1 = esquerda
        this.isAlive = true;
        this.health = 3;

        // Controlo de estado de morte e ataque
        this.isDying = false;
        this.deathTimer = 0;
        
        this.attackCooldown = 2.5; // Tempo entre cada arremesso de sucata
        this.attackTimer = 0;
        this.scrapToSpawn = null; // Registo para a cena principal capturar o projétil

        // --- SISTEMA DE SPRITE E ANIMAÇÃO ---
        this.spriteSheet = new Image();
        this.spriteSheet.src = 'assets/images/enemy_cart.png';
        
        this.totalCols = 6;
        this.totalRows = 3; 
        this.currentFrame = 0;
        this.frameTimer = 0;
        this.frameInterval = 0.12; 
        
        this.animationRow = 0; // 0 = Andar, 1 = Atirar, 2 = Dano
    }

    takeDamage(amount) {
        if (!this.isAlive || this.isDying) return;

        this.health -= amount;
        
        if (this.health <= 0) {
            this.isDying = true;
            this.deathTimer = 0.6; // Demora 0.6 segundos a morrer (mostrando a animação de dano)
            this.animationRow = 2; // Linha de dano/reação
            this.currentFrame = 0;
        } else {
            // Reação rápida ao dano
            this.animationRow = 2;
            this.currentFrame = 0;
            setTimeout(() => {
                if (this.isAlive && !this.isDying) this.animationRow = 0;
            }, 300);
        }
    }

    update(dt, playerX, playerY) {
        if (!this.isAlive) return;

        // Limpa o pedido de sucata anterior
        this.scrapToSpawn = null;

        // Se estiver a morrer, aguarda o temporizador antes de sumir de vez
        if (this.isDying) {
            this.deathTimer -= dt;
            if (this.deathTimer <= 0) {
                this.isAlive = false;
            }
            return;
        }

        // --- SISTEMA DE ATAQUE (Atirar Sucata) ---
        this.attackTimer += dt;
        if (this.attackTimer >= this.attackCooldown) {
            this.attackTimer = 0;
            this.animationRow = 1; // Linha de atirar na spritesheet
            this.currentFrame = 0;

            // Define a direção do projétil com base em onde o player está
            const dir = playerX < this.x ? -1 : 1;
            this.direction = dir; // Vira-se para o player ao atacar

            const spawnX = dir === 1 ? (this.x + this.width) : (this.x - 38);
            const spawnY = this.y + (this.height / 2);
            
            const randomImageIndex = Math.floor(Math.random() * 3);

            // Cria o objeto de sucata para a cena principal gerir com a imagem sorteada
            this.scrapToSpawn = {
                x: spawnX,
                y: spawnY,
                vx: dir * 250, // Velocidade da sucata
                width: 38,
                height: 38,
                imageIndex: randomImageIndex
            };

            // Retorna à animação de andar após um curto período de lançamento
            setTimeout(() => {
                if (this.isAlive && !this.isDying) {
                    this.animationRow = 0;
                }
            }, 500);
        }

        // Se não estiver a atacar, faz a patrulha normal
        if (this.animationRow !== 1) {
            this.x += this.speed * this.direction * dt;

            if (this.x > this.maxX) {
                this.x = this.maxX;
                this.direction = -1;
            } else if (this.x < this.minX) {
                this.x = this.minX;
                this.direction = 1;
            }
        }

        // Atualizar animação dos frames
        this.frameTimer += dt;
        if (this.frameTimer >= this.frameInterval) {
            this.frameTimer = 0;
            this.currentFrame = (this.currentFrame + 1) % this.totalCols;
        }
    }

    draw(ctx, camera) {
        if (!this.isAlive) return;

        let screenX = this.x - camera.x;
        let screenY = this.y - camera.y;

        ctx.save();
        ctx.imageSmoothingEnabled = false;

        if (this.spriteSheet.complete && this.spriteSheet.naturalWidth !== 0) {
            let frameWidth = this.spriteSheet.width / this.totalCols;
            let frameHeight = this.spriteSheet.height / this.totalRows;

            if (this.direction === -1) {
                ctx.scale(-1, 1);
                screenX = -screenX - this.width;
            }

            ctx.drawImage(
                this.spriteSheet,
                this.currentFrame * frameWidth, this.animationRow * frameHeight, frameWidth, frameHeight,
                screenX, screenY, this.width, this.height
            );
        } else {
            ctx.fillStyle = '#dc2626';
            ctx.fillRect(screenX, screenY, this.width, this.height);
        }

        ctx.restore();
    }
}