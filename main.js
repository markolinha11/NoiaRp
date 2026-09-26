import Input from './core/Input.js';
import Camera from './core/Camera.js';
import AudioManager from './core/AudioManager.js';
import MenuScene from './scenes/MenuScene.js';
import GameScene from './scenes/GameScene.js';

class Engine {
    constructor() {
        this.canvas = document.getElementById('gameCanvas');
        this.ctx = this.canvas.getContext('2d');
        this.input = new Input();
        this.camera = new Camera(this.canvas.width, this.canvas.height);
        
        // Gerenciador de Áudio
        this.audio = new AudioManager();
        
        this.isLoading = true;
        this.loadingProgress = 0;
        
        this.currentScene = null;
        this.lastTime = 0;

        this.initEngine();
        this.setupAudioInteraction();
    }

    // Libera o AudioContext do navegador no primeiro clique, toque ou tecla do usuário
    setupAudioInteraction() {
        const unlockAudio = () => {
            this.audio.init();
            window.removeEventListener('keydown', unlockAudio);
            window.removeEventListener('click', unlockAudio);
            window.removeEventListener('touchstart', unlockAudio);
        };
        window.addEventListener('keydown', unlockAudio);
        window.addEventListener('click', unlockAudio);
        window.addEventListener('touchstart', unlockAudio);
    }

    initEngine() {
        // Simula o carregamento da engine e carrega os arquivos de áudio locais
        const interval = setInterval(async () => {
            this.loadingProgress += 20;
            
            if (this.loadingProgress === 40) {
                // Carrega os áudios reais da pasta assets/audio/
                await this.audio.loadBGM('assets/audio/menu.mp3');
                await this.audio.loadSFX('move', 'assets/audio/bipe.mp3');
                await this.audio.loadSFX('select', 'assets/audio/bipe.mp3');
                await this.audio.loadSFX('coin', 'assets/audio/coin.mp3');
                await this.audio.loadSFX('tiro', 'assets/audio/tiro.mp3');
                
                // Áudios de voz dos projéteis dos inimigos adicionados:
                await this.audio.loadSFX('voz_garrafada', 'assets/audio/voz_garrafada.mp3');
                await this.audio.loadSFX('voz_pneu', 'assets/audio/voz_pneu.mp3');
                await this.audio.loadSFX('voz_madeira', 'assets/audio/voz_madeira.mp3');
            }

            if (this.loadingProgress >= 100) {
                clearInterval(interval);
                this.isLoading = false;
                this.currentScene = new MenuScene(this);
                this.audio.playBGM(); // Toca a música de fundo em loop ao finalizar o load
            }
        }, 300);
    }

    changeScene(sceneName) {
        if (sceneName === 'menu') {
            this.currentScene = new MenuScene(this);
            this.audio.playBGM(); // Retorna e toca a música ao voltar pro menu
        } else if (sceneName === 'game') {
            this.audio.stopBGM(); // Para a música do menu imediatamente ao entrar no jogo
            this.currentScene = new GameScene(this.camera, this);
        }
    }

    start() {
        this.lastTime = performance.now();
        requestAnimationFrame(timestamp => this.loop(timestamp));
    }

    loop(timestamp) {
        const dt = (timestamp - this.lastTime) / 1000;
        this.lastTime = timestamp;

        if (!isNaN(dt) && dt < 0.1) {
            this.update(dt);
            this.render();
        }

        requestAnimationFrame(timestamp => this.loop(timestamp));
    }

    update(dt) {
        if (this.isLoading) return;

        if (this.currentScene && this.currentScene.update) {
            this.currentScene.update(dt, this.input);
        }
    }

    render() {
        this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);

        if (this.isLoading) {
            this.ctx.fillStyle = '#05070c';
            this.ctx.fillRect(0, 0, this.canvas.width, this.canvas.height);

            this.ctx.fillStyle = '#ffffff';
            this.ctx.font = 'bold 22px sans-serif';
            this.ctx.textAlign = 'center';
            this.ctx.fillText('CARREGANDO ENGINE...', this.canvas.width / 2, this.canvas.height / 2 - 30);

            const barWidth = 300;
            const barHeight = 12;
            const barX = (this.canvas.width - barWidth) / 2;
            const barY = this.canvas.height / 2 + 10;

            this.ctx.strokeStyle = '#334155';
            this.ctx.lineWidth = 2;
            this.ctx.strokeRect(barX, barY, barWidth, barHeight);

            const fillWidth = (barWidth * this.loadingProgress) / 100;
            this.ctx.fillStyle = '#38bdf8';
            this.ctx.fillRect(barX + 2, barY + 2, fillWidth - 4, barHeight - 4);

            this.ctx.font = '13px sans-serif';
            this.ctx.fillStyle = '#64748b';
            this.ctx.fillText(`${this.loadingProgress}%`, this.canvas.width / 2, barY + 35);
            this.ctx.textAlign = 'start';
            return;
        }

        if (this.currentScene && this.currentScene.render) {
            this.currentScene.render(this.ctx, this.canvas);
        }
    }

    fillRoundedRect(ctx, x, y, width, height, radius) {
        ctx.fillRect(x, y, width, height);
    }

    strokeRoundedRect(ctx, x, y, width, height, radius) {
        ctx.strokeRect(x, y, width, height);
    }
}

window.addEventListener('DOMContentLoaded', () => {
    const engine = new Engine();
    engine.start();
});