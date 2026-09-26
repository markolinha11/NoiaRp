export default class MenuScene {
    constructor(engine) {
        this.engine = engine;
        this.options = ['INICIAR JOGO', 'OPÇÕES', 'CRÉDITOS'];
        this.selectedIndex = 0;
        this.currentSubMenu = 'main'; // 'main', 'options', 'credits'
    }

    update(dt, input) {
        if (this.currentSubMenu === 'main') {
            let previousIndex = this.selectedIndex;

            // Navegação no Menu Principal com suporte a som de bipe
            if (input.isPressed('ArrowUp') || input.isPressed('KeyW')) {
                this.selectedIndex = (this.selectedIndex - 1 + this.options.length) % this.options.length;
            }
            if (input.isPressed('ArrowDown') || input.isPressed('KeyS')) {
                this.selectedIndex = (this.selectedIndex + 1) % this.options.length;
            }

            // Se mudou de opção, toca o som de bipe (tum)
            if (this.selectedIndex !== previousIndex) {
                this.engine.audio.playSFX('move');
            }

            // Confirmação (Enter ou Espaço)
            if (input.isPressed('Enter') || input.isPressed('Space')) {
                this.engine.audio.playSFX('select');
                this.selectOption();
            }
        } else {
            // Voltar ao menu principal com ESC ou Enter/Espaço
            if (input.isPressed('Escape') || input.isPressed('Enter') || input.isPressed('Space')) {
                this.engine.audio.playSFX('select');
                this.currentSubMenu = 'main';
            }
        }
    }

    selectOption() {
        const choice = this.options[this.selectedIndex];
        if (choice === 'INICIAR JOGO') {
            this.engine.changeScene('game');
        } else if (choice === 'OPÇÕES') {
            this.currentSubMenu = 'options';
        } else if (choice === 'CRÉDITOS') {
            this.currentSubMenu = 'credits';
        }
    }

    render(ctx, canvas) {
        ctx.fillStyle = '#090d16';
        ctx.fillRect(0, 0, canvas.width, canvas.height);

        ctx.strokeStyle = 'rgba(56, 189, 248, 0.05)';
        ctx.lineWidth = 1;
        for (let i = 0; i < canvas.width; i += 40) {
            ctx.beginPath();
            ctx.moveTo(i, 0);
            ctx.lineTo(i, canvas.height);
            ctx.stroke();
        }

        if (this.currentSubMenu === 'main') {
            ctx.fillStyle = '#38bdf8';
            ctx.font = 'bold 42px sans-serif';
            ctx.textAlign = 'center';
            ctx.shadowColor = 'rgba(56, 189, 248, 0.5)';
            ctx.shadowBlur = 15;
            ctx.fillText('MINI ENGINE 2D', canvas.width / 2, 110);
            ctx.shadowBlur = 0;

            ctx.fillStyle = '#64748b';
            ctx.font = '14px sans-serif';
            ctx.fillText('v1.2.0 • Modular Architecture', canvas.width / 2, 140);

            const startY = 220;
            const spacing = 50;

            this.options.forEach((option, index) => {
                const isSelected = index === this.selectedIndex;
                
                if (isSelected) {
                    ctx.fillStyle = 'rgba(56, 189, 248, 0.15)';
                    ctx.fillRect(canvas.width / 2 - 160, startY + (index * spacing) - 30, 320, 42);
                    ctx.strokeStyle = '#38bdf8';
                    ctx.lineWidth = 2;
                    ctx.strokeRect(canvas.width / 2 - 160, startY + (index * spacing) - 30, 320, 42);
                    
                    ctx.fillStyle = '#38bdf8';
                } else {
                    ctx.fillStyle = '#94a3b8';
                }

                ctx.font = 'bold 20px sans-serif';
                ctx.fillText(option, canvas.width / 2, startY + (index * spacing));
            });

            ctx.fillStyle = '#475569';
            ctx.font = '13px sans-serif';
            ctx.fillText('Use as Setas (↑ ↓) para navegar e ENTER para selecionar', canvas.width / 2, canvas.height - 30);

        } else if (this.currentSubMenu === 'options') {
            ctx.fillStyle = '#ffffff';
            ctx.font = 'bold 28px sans-serif';
            ctx.textAlign = 'center';
            ctx.fillText('OPÇÕES DO SISTEMA', canvas.width / 2, 120);

            ctx.font = '16px sans-serif';
            ctx.fillStyle = '#94a3b8';
            ctx.fillText('• Controles: Setas Direcionais / WASD / Espaço', canvas.width / 2, 200);
            ctx.fillText('• Pulo Duplo: Ativado por padrão', canvas.width / 2, 240);
            ctx.fillText('• Sistema de Áudio: Ativo (BGM & SFX)', canvas.width / 2, 280);

            ctx.fillStyle = '#38bdf8';
            ctx.font = 'bold 15px sans-serif';
            ctx.fillText('Pressione ESC ou ENTER para voltar', canvas.width / 2, 380);

        } else if (this.currentSubMenu === 'credits') {
            ctx.fillStyle = '#ffffff';
            ctx.font = 'bold 28px sans-serif';
            ctx.textAlign = 'center';
            ctx.fillText('CRÉDITOS DA ENGINE', canvas.width / 2, 120);

            ctx.font = '16px sans-serif';
            ctx.fillStyle = '#94a3b8';
            ctx.fillText('Desenvolvido por: Marcos & Inteligência Artificial', canvas.width / 2, 200);
            ctx.fillText('Arquitetura: HTML5 Canvas & Web Audio API', canvas.width / 2, 240);
            ctx.fillText('Projeto: MS Serviços Elétricos / Engine 2D', canvas.width / 2, 280);

            ctx.fillStyle = '#38bdf8';
            ctx.font = 'bold 15px sans-serif';
            ctx.fillText('Pressione ESC ou ENTER para voltar', canvas.width / 2, 380);
        }

        ctx.textAlign = 'start';
    }
}