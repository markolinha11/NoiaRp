export default class AudioManager {
    constructor() {
        this.ctx = null;
        this.bgmBuffer = null;
        this.bgmSource = null;
        this.sfxBuffers = {};
        this.isInitialized = false;
        this.musicVolume = 0.5;
        this.sfxVolume = 0.7;
    }

    // Inicializa e retoma o AudioContext de forma segura
    async init() {
        const AudioContext = window.AudioContext || window.webkitAudioContext;
        if (!this.ctx) {
            this.ctx = new AudioContext();
        }
        if (this.ctx.state === 'suspended') {
            await this.ctx.resume();
        }
        this.isInitialized = true;
    }

    // Carrega a música de fundo (BGM)
    async loadBGM(url) {
        await this.init();
        try {
            const response = await fetch(url);
            if (!response.ok) throw new Error(`HTTP error! status: ${response.status} (URL: ${url})`);
            const arrayBuffer = await response.arrayBuffer();
            this.bgmBuffer = await this.ctx.decodeAudioData(arrayBuffer);
        } catch (e) {
            console.warn('Aviso: Não foi possível carregar o arquivo de BGM local. Usando som padrão.', e);
        }
    }

    // Carrega o efeito sonoro (SFX) com tratamento seguro de promessa para o decodeAudioData
    async loadSFX(name, url) {
        await this.init();
        try {
            const response = await fetch(url);
            if (!response.ok) throw new Error(`HTTP error! status: ${response.status} (URL: ${url})`);
            const arrayBuffer = await response.arrayBuffer();
            
            // Decodificação compatível com todas as versões do AudioContext
            this.sfxBuffers[name] = await new Promise((resolve, reject) => {
                this.ctx.decodeAudioData(arrayBuffer, (buffer) => {
                    resolve(buffer);
                }, (error) => {
                    reject(error);
                });
            });
            console.log(`SFX '${name}' carregado com sucesso de ${url}`);
        } catch (e) {
            console.warn(`Aviso: Não foi possível carregar o SFX '${name}'. Usando bip sintético. Detalhes:`, e);
        }
    }

    // Toca a música de fundo em loop
    playBGM() {
        if (!this.isInitialized || !this.bgmBuffer) return;
        this.stopBGM();

        if (this.ctx.state === 'suspended') {
            this.ctx.resume();
        }

        this.bgmSource = this.ctx.createBufferSource();
        this.bgmSource.buffer = this.bgmBuffer;
        this.bgmSource.loop = true;

        const gainNode = this.ctx.createGain();
        gainNode.gain.value = this.musicVolume;

        this.bgmSource.connect(gainNode);
        gainNode.connect(this.ctx.destination);
        this.bgmSource.start(0);
    }

    // Para a música de fundo
    stopBGM() {
        if (this.bgmSource) {
            try {
                this.bgmSource.stop();
                this.bgmSource.disconnect();
            } catch (e) {}
            this.bgmSource = null;
        }
    }

    // Toca o efeito sonoro (bipe ou arquivo real)
    playSFX(name) {
        if (!this.isInitialized) return;

        if (this.ctx && this.ctx.state === 'suspended') {
            this.ctx.resume();
        }

        if (this.sfxBuffers[name]) {
            const source = this.ctx.createBufferSource();
            source.buffer = this.sfxBuffers[name];

            const gainNode = this.ctx.createGain();
            gainNode.gain.value = this.sfxVolume;

            source.connect(gainNode);
            gainNode.connect(this.ctx.destination);
            source.start(0);
            return;
        }

        // Fallback de segurança (bipe sintético caso o arquivo não carregue)
        try {
            const osc = this.ctx.createOscillator();
            const gain = this.ctx.createGain();
            osc.type = name === 'select' ? 'triangle' : 'sine';
            osc.frequency.setValueAtTime(name === 'select' ? 600 : 400, this.ctx.currentTime);
            
            gain.gain.setValueAtTime(this.sfxVolume, this.ctx.currentTime);
            gain.gain.exponentialRampToValueAtTime(0.001, this.ctx.currentTime + 0.1);

            osc.connect(gain);
            gain.connect(this.ctx.destination);
            osc.start();
            osc.stop(this.ctx.currentTime + 0.1);
        } catch (e) {}
    }
}