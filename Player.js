import SpriteAnimator from '../core/SpriteAnimator.js';
import { checkCollision } from '../core/Collision.js';

export default class Player {
    constructor(x, y) {
        // --- TAMANHO AUMENTADO ---
        this.width = 96;  // Um pouco maior que o inimigo (88)
        this.height = 72; // Um pouco maior que o inimigo (66)
        this.originalHeight = 72; // Altura normal para quando levantar
        
        // Ajuste no Y para compensar o aumento de tamanho e continuar na linha da rua
        this.x = x;
        this.y = y - (this.height - 48); 
        
        // Física e Estados
        this.vx = 0;
        this.vy = 0;
        this.walkSpeed = 180;
        this.runSpeed = 320;      // Velocidade quando está correndo
        this.speed = this.walkSpeed;
        this.gravity = 900;
        this.jumpForce = -400;
        this.isGrounded = false;
        this.canDoubleJump = false;
        this.facingRight = true;
        this.isRunning = false;   // Estado de corrida
        
        // Controlo de Ações (Tiro, Soco e Invulnerabilidade/Piscar)
        this.isShooting = false;
        this.shootTimer = 0;
        this.isPunching = false;
        this.punchTimer = 0;
        this.isCrouching = false;
        
        this.invulnerableTimer = 0; // Temporizador de invulnerabilidade (2 segundos)

        // Registo de bala para a cena principal capturar
        this.bulletToSpawn = null;

        // Carregar a Spritesheet do Jogador
        this.image = new Image();
        this.image.src = 'assets/images/player_spritesheet.png';

        const COLUMNS = 6;
        const ROWS = 6;

        // Configuração das animações (com idle lento)
        this.animator = new SpriteAnimator(this.image, 32, 32, {
            idle: { row: 0, frames: 6, frameInterval: 0.25 },
            walk: { row: 1, frames: 6, frameInterval: 0.10 },
            run:  { row: 2, frames: 6, frameInterval: 0.08 },
            jump: { row: 3, frames: 3, frameInterval: 0.12 },
            punch:{ row: 4, frames: 6, frameInterval: 0.10 },
            shoot:{ row: 5, frames: 6, frameInterval: 0.10 }
        });

        this.image.onload = () => {
            if (this.image.naturalWidth > 0 && this.image.naturalHeight > 0) {
                this.animator.frameWidth = this.image.naturalWidth / COLUMNS;
                this.animator.frameHeight = this.image.naturalHeight / ROWS;
            }
        };
    }

    // Método chamado quando o player leva dano
    takeHit(inventory) {
        if (this.invulnerableTimer > 0) return false; // Se estiver piscando/invulnerável, ignora o dano

        // Tira 20 de HP (5 ataques = 100 de HP, perdendo 1 vida ao esgotar)
        const isGameOver = inventory.takeDamage(20); 
        
        // Ativa 2 segundos de invulnerabilidade e piscar
        this.invulnerableTimer = 2.0;

        return isGameOver;
    }

    update(dt, input, platforms) {
        // Limpa o pedido de bala anterior a cada frame
        this.bulletToSpawn = null;

        // Atualiza o tempo de invulnerabilidade
        if (this.invulnerableTimer > 0) {
            this.invulnerableTimer -= dt;
            if (this.invulnerableTimer < 0) {
                this.invulnerableTimer = 0;
            }
        }

        // --- 1. TECLA S (Abaixar) ---
        this.isCrouching = input.isDown('KeyS');
        if (this.isCrouching && this.isGrounded) {
            this.height = this.originalHeight * 0.6; // Fica mais baixo
            this.vx = 0; // Para ao abaixar
            this.isRunning = false;
        } else {
            this.height = this.originalHeight;
        }

        // --- 2. MOVIMENTO HORIZONTAL (Teclas A e D / Double-Tap para Correr) ---
        this.vx = 0;
        let isMoving = false;

        if (!this.isCrouching && !this.isShooting && !this.isPunching) {
            const holdingLeft = input.isDown('KeyA') || input.isDown('ArrowLeft');
            const holdingRight = input.isDown('KeyD') || input.isDown('ArrowRight');
            
            const doubleTapLeft = input.isDoubleTap('KeyA') || input.isDoubleTap('ArrowLeft');
            const doubleTapRight = input.isDoubleTap('KeyD') || input.isDoubleTap('ArrowRight');

            // Ativa o modo de corrida se deu double-tap na direção correspondente
            if (doubleTapLeft) {
                this.isRunning = true;
                this.facingRight = false;
            } else if (doubleTapRight) {
                this.isRunning = true;
                this.facingRight = true;
            }

            // Se soltou todas as teclas de movimento, para de correr
            if (!holdingLeft && !holdingRight) {
                this.isRunning = false;
            }

            // Define a velocidade com base no estado de corrida
            this.speed = this.isRunning ? this.runSpeed : this.walkSpeed;

            if (holdingLeft) {
                this.vx = -this.speed;
                this.facingRight = false;
                isMoving = true;
            } else if (holdingRight) {
                this.vx = this.speed;
                this.facingRight = true;
                isMoving = true;
            } else {
                this.isRunning = false;
            }
        } else {
            this.isRunning = false;
        }

        // --- 3. PULO (Tecla W) ---
        const jumpPressed = input.isPressed('KeyW') || input.isPressed('ArrowUp');
        if (jumpPressed && !this.isCrouching && !this.isShooting) {
            if (this.isGrounded) {
                this.vy = this.jumpForce;
                this.isGrounded = false;
                this.canDoubleJump = true;
            } else if (this.canDoubleJump) {
                this.vy = this.jumpForce * 0.9;
                this.canDoubleJump = false;
            }
        }

        // --- 4. CLIQUE ESQUERDO DO MOUSE (Atirar) ---
        if (input.isMousePressed(0) && !this.isShooting && !this.isPunching) {
            this.isShooting = true;
            this.shootTimer = 0.4; // Duração da animação de tiro

            // Define a direção (1 para direita, -1 para esquerda)
            const direction = this.facingRight ? 1 : -1;
            
            // Calcula a posição de saída da bala de acordo com a orientação
            const spawnX = this.facingRight ? (this.x + this.width) : (this.x - 12);
            const spawnY = this.y + (this.height / 2) - 4;

            // Cria o objeto com os dados para a cena processar
            this.bulletToSpawn = { x: spawnX, y: spawnY, direction: direction };
        }

        if (this.isShooting) {
            this.shootTimer -= dt;
            if (this.shootTimer <= 0) {
                this.isShooting = false;
            }
        }

        // --- 5. CLIQUE DIREITO DO MOUSE (Socar) ---
        if (input.isMousePressed(2) && !this.isPunching && !this.isShooting) {
            this.isPunching = true;
            this.punchTimer = 0.4; // Duração da animação de soco
        }

        if (this.isPunching) {
            this.punchTimer -= dt;
            if (this.punchTimer <= 0) {
                this.isPunching = false;
            }
        }

        // Aplicar Gravidade
        this.vy += this.gravity * dt;

        // Atualizar Posição X e Colisão Horizontal
        this.x += this.vx * dt;
        for (let p of platforms) {
            if (checkCollision(this, p)) {
                if (this.vx > 0) this.x = p.x - this.width;
                else if (this.vx < 0) this.x = p.x + p.width;
            }
        }

        // Atualizar Posição Y e Colisão Vertical
        this.isGrounded = false;
        this.y += this.vy * dt;
        for (let p of platforms) {
            if (checkCollision(this, p)) {
                if (this.vy > 0) {
                    this.y = p.y - this.height;
                    this.vy = 0;
                    this.isGrounded = true;
                    this.canDoubleJump = false;
                } else if (this.vy < 0) {
                    this.y = p.y + p.height;
                    this.vy = 0;
                }
            }
        }

        // --- DEFINIR ANIMAÇÃO ATUAL ---
        if (!this.isGrounded) {
            this.animator.setAnimation('jump');
        } else if (this.isPunching) {
            this.animator.setAnimation('punch');
        } else if (this.isShooting) {
            this.animator.setAnimation('shoot');
        } else if (this.isCrouching) {
            this.animator.setAnimation('idle'); 
        } else if (isMoving) {
            if (this.isRunning) {
                this.animator.setAnimation('run');
            } else {
                this.animator.setAnimation('walk');
            }
        } else {
            this.animator.setAnimation('idle');
        }

        this.animator.update(dt);
    }

    draw(ctx, camera) {
        ctx.save();
        ctx.imageSmoothingEnabled = false;

        // Efeito de piscar durante a invulnerabilidade (alterna a opacidade rapidamente)
        if (this.invulnerableTimer > 0) {
            if (Math.floor(this.invulnerableTimer * 10) % 2 === 0) {
                ctx.globalAlpha = 0.4;
            }
        }

        if (!this.image || !this.image.complete || this.image.naturalWidth === 0) {
            ctx.fillStyle = '#38bdf8';
            ctx.fillRect(this.x - camera.x, this.y - camera.y, this.width, this.height);
            ctx.restore();
            return;
        }

        this.animator.draw(
            ctx, 
            this.x - camera.x, 
            this.y - camera.y, 
            this.width, 
            this.height, 
            this.facingRight
        );

        ctx.restore();
    }
}