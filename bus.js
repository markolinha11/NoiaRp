export default class Bus {
    constructor(x, y) {
        this.x = x;
        this.y = y;
        this.width = 160; // Tamanho do ônibus no mundo
        this.height = 70;
    }

    draw(ctx, camera) {
        ctx.save();
        ctx.imageSmoothingEnabled = false;

        let renderX = this.x - camera.x;
        let renderY = this.y - camera.y;

        // Corpo principal do ônibus (Laranja/Metropolitano ou cor de sua preferência)
        ctx.fillStyle = '#d97706'; 
        ctx.fillRect(renderX, renderY, this.width, this.height);
        ctx.strokeStyle = '#78350f';
        ctx.lineWidth = 3;
        ctx.strokeRect(renderX, renderY, this.width, this.height);

        // Para-brisa dianteiro
        ctx.fillStyle = '#38bdf8';
        ctx.fillRect(renderX + 120, renderY + 10, 30, 35);
        ctx.strokeRect(renderX + 120, renderY + 10, 30, 35);

        // Janelas dos passageiros
        for (let i = 0; i < 3; i++) {
            ctx.fillRect(renderX + 15 + (i * 32), renderY + 10, 24, 30);
            ctx.strokeRect(renderX + 15 + (i * 32), renderY + 10, 24, 30);
        }

        // Rodas do ônibus
        ctx.fillStyle = '#1e293b';
        ctx.beginPath();
        ctx.arc(renderX + 35, renderY + this.height, 12, 0, Math.PI * 2);
        ctx.arc(renderX + 130, renderY + this.height, 12, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();

        // ** A PORTA ABERTA (Indicada em verde escuro/vazia) **
        ctx.fillStyle = '#065f46'; // Interior escuro da porta
        ctx.fillRect(renderX + 95, renderY + 20, 20, 50);
        ctx.strokeStyle = '#022c22';
        ctx.strokeRect(renderX + 95, renderY + 20, 20, 50);

        // Placa indicativa ou letreiro no topo do ônibus
        ctx.fillStyle = '#1e293b';
        ctx.fillRect(renderX + 40, renderY - 12, 80, 14);
        ctx.fillStyle = '#22c55e'; // Letreiro verde piscando/aceso
        ctx.font = 'bold 9px sans-serif';
        ctx.textAlign = 'center';
        ctx.fillText('TERMINAL', renderX + 80, renderY - 2);

        ctx.restore();
    }
}