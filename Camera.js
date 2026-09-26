export default class Camera {
    constructor(width, height) {
        this.x = 0;
        this.y = 0;
        this.width = width;
        this.height = height;
        this.worldWidth = 2400;
        this.worldHeight = 450;
    }

    follow(target) {
        this.x = target.x + target.width / 2 - this.width / 2;
        this.y = target.y + target.height / 2 - this.height / 2;

        if (this.x < 0) this.x = 0;
        if (this.x > this.worldWidth - this.width) this.x = this.worldWidth - this.width;
        if (this.y < 0) this.y = 0;
        if (this.y > this.worldHeight - this.height) this.y = this.worldHeight - this.height;
    }
}