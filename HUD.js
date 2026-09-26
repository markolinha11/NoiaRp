export default class HUD {
    constructor(inventory) {
        this.inventory = inventory;
    }

    render(ctx, canvas) {
        ctx.save();
        
        // --- Caixa de Fundo do HUD ---
        ctx.fillStyle = 'rgba(15, 23, 42, 0.75)';
        ctx.strokeStyle = '#334155';
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.roundRect(20, 20, 240, 80, 10);
        ctx.fill();
        ctx.stroke();

        // --- Barra de Vida (HP) ---
        ctx.fillStyle = '#ef4444';
        ctx.font = 'bold 12px sans-serif';
        ctx.fillText('HP', 35, 42);

        // Fundo da barra
        ctx.fillStyle = '#1e293b';
        ctx.fillRect(60, 32, 160, 10);

        // Preenchimento da vida
        const hpPercentage = this.inventory.health / this.inventory.maxHealth;
        ctx.fillStyle = '#22c55e';
        ctx.fillRect(60, 32, 160 * hpPercentage, 10);

        // --- Contador de Moedas e Pontuação ---
        ctx.fillStyle = '#fbbf24';
        ctx.beginPath();
        ctx.arc(42, 62, 7, 0, Math.PI * 2);
        ctx.fill();
        ctx.strokeStyle = '#b45309';
        ctx.lineWidth = 1.5;
        ctx.stroke();

        ctx.fillStyle = '#ffffff';
        ctx.font = 'bold 13px sans-serif';
        ctx.fillText(`: ${this.inventory.coins}`, 55, 67);

        ctx.fillStyle = '#94a3b8';
        ctx.font = '12px sans-serif';
        ctx.fillText(`Pts: ${this.inventory.score}`, 115, 67);

        // --- Contador de Vidas ---
        ctx.fillStyle = '#ec4899';
        ctx.font = 'bold 13px sans-serif';
        ctx.fillText(`Vidas: ${this.inventory.lives}`, 180, 67);

        ctx.restore();
    }
}