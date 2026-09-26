export default class SpriteAnimator {
    constructor(image, frameWidth, frameHeight, animations) {
        this.image = image;
        this.frameWidth = frameWidth;
        this.frameHeight = frameHeight;
        this.animations = animations;
        
        this.currentAnim = 'idle';
        this.currentFrameIndex = 0;
        this.frameTimer = 0;
        this.frameInterval = 0.10; // Padrão global
    }

    setAnimation(name) {
        if (this.currentAnim !== name && this.animations && this.animations[name]) {
            this.currentAnim = name;
            this.currentFrameIndex = 0;
            this.frameTimer = 0;
        }
    }

    update(dt) {
        if (!this.animations) return;
        
        const anim = this.animations[this.currentAnim];
        if (!anim || !anim.frames || anim.frames <= 1) return;

        // Utiliza o frameInterval próprio da animação se existir, senão usa o padrão
        const speed = anim.frameInterval !== undefined ? anim.frameInterval : this.frameInterval;

        this.frameTimer += dt;
        if (this.frameTimer >= speed) {
            this.frameTimer = 0;
            this.currentFrameIndex = (this.currentFrameIndex + 1) % anim.frames;
        }
    }

    draw(ctx, x, y, width, height, facingRight = true) {
        if (!this.image || !this.image.complete || this.image.naturalWidth === 0) return;

        const anim = (this.animations && this.animations[this.currentAnim]) ? this.animations[this.currentAnim] : { row: 0, frames: 1 };
        
        const sourceX = this.currentFrameIndex * this.frameWidth;
        const sourceY = (anim.row || 0) * this.frameHeight;

        ctx.save();
        if (!facingRight) {
            ctx.translate(x + width / 2, y + height / 2);
            ctx.scale(-1, 1);
            ctx.drawImage(
                this.image,
                sourceX, sourceY, this.frameWidth, this.frameHeight,
                -width / 2, -height / 2, width, height
            );
        } else {
            ctx.drawImage(
                this.image,
                sourceX, sourceY, this.frameWidth, this.frameHeight,
                x, y, width, height
            );
        }
        ctx.restore();
    }
}