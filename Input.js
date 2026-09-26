export default class Input {
    constructor() {
        this.keys = {};
        this.pressed = {};
        this.lastTapTime = {}; // Armazena o momento do último toque de cada tecla
        
        // Controlo do Rato
        this.mouse = {
            leftPressed: false,
            rightPressed: false,
            leftDown: false,
            rightDown: false
        };

        window.addEventListener('keydown', e => {
            if (!this.keys[e.code]) {
                this.pressed[e.code] = true;

                // --- LÓGICA DE DOUBLE-TAP ---
                const currentTime = Date.now();
                if (this.lastTapTime[e.code] && (currentTime - this.lastTapTime[e.code]) < 300) {
                    this.doubleTap = this.doubleTap || {};
                    this.doubleTap[e.code] = true;
                    this.lastTapTime[e.code] = 0; // Reseta para evitar triplo toque acidental
                } else {
                    this.lastTapTime[e.code] = currentTime;
                }
            }
            this.keys[e.code] = true;
        });

        window.addEventListener('keyup', e => {
            this.keys[e.code] = false;
        });

        // Eventos do Rato
        window.addEventListener('mousedown', e => {
            if (e.button === 0) { // Botão Esquerdo (Tiro)
                this.mouse.leftDown = true;
                this.mouse.leftPressed = true;
            } else if (e.button === 2) { // Botão Direito (Soco)
                this.mouse.rightDown = true;
                this.mouse.rightPressed = true;
            }
        });

        window.addEventListener('mouseup', e => {
            if (e.button === 0) {
                this.mouse.leftDown = false;
            } else if (e.button === 2) {
                this.mouse.rightDown = false;
            }
        });

        // Impede que o menu de contexto do botão direito apareça no jogo
        window.addEventListener('contextmenu', e => e.preventDefault());

        this.bindTouch('btn-left', 'ArrowLeft');
        this.bindTouch('btn-right', 'ArrowRight');
        this.bindTouch('btn-jump', 'Space');
    }

    bindTouch(elementId, keyCode) {
        const el = document.getElementById(elementId);
        if (!el) return;
        const press = (e) => { e.preventDefault(); this.keys[keyCode] = true; this.pressed[keyCode] = true; };
        const release = (e) => { e.preventDefault(); this.keys[keyCode] = false; };

        el.addEventListener('touchstart', press);
        el.addEventListener('touchend', release);
        el.addEventListener('mousedown', press);
        el.addEventListener('mouseup', release);
    }

    isDown(code) { return !!this.keys[code]; }
    
    isPressed(code) { 
        const val = !!this.pressed[code];
        this.pressed[code] = false;
        return val;
    }

    // Verifica se a tecla foi tocada duas vezes rapidamente (consumindo o estado)
    isDoubleTap(code) {
        if (this.doubleTap && this.doubleTap[code]) {
            this.doubleTap[code] = false;
            return true;
        }
        return false;
    }

    // Métodos para verificar se o rato foi clicado (consumindo o estado tal como o isPressed)
    isMousePressed(button) {
        if (button === 0) {
            const val = this.mouse.leftPressed;
            this.mouse.leftPressed = false;
            return val;
        } else if (button === 2) {
            const val = this.mouse.rightPressed;
            this.mouse.rightPressed = false;
            return val;
        }
        return false;
    }
}