export default class Bullet {
    constructor(x, y, direction) {
        this.x = x;
        this.y = y;
        this.width = 12;
        this.height = 6;
        this.speed = 450; // Velocidade em que a bala se desloca
        this.direction = direction; // 1 para a direita, -1 para a esquerda
        this.active = true;
    }

    update(dt, platforms) {
        // Move a bala na direção horizontal
        this.x += this.speed * this.direction * dt;

        // Se bater numa plataforma, a bala desativa-se (some)
        if (platforms) {
            for (let p of platforms) {
                if (
                    this.x < p.x + p.width &&
                    this.x + this.width > p.x &&
                    this.y < p.y + p.height &&
                    this.y + this.height > p.y
                ) {
                    this.active = false;
                    break;
                }
            }
        }
    }

    draw(ctx, camera) {
        if (!this.active) return;
        
        ctx.fillStyle = '#facc15'; // Cor amarela brilhante para a bala
        ctx.fillRect(this.x - camera.x, this.y - camera.y, this.width, this.height);
    }
}