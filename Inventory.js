export default class Inventory {
    constructor() {
        this.coins = 0;
        this.score = 0;
        this.maxHealth = 100;
        this.health = 100;
        this.lives = 5; // Começa com 5 vidas conforme solicitado
        this.keys = 0;
        this.items = [];
        this.nextLifeCoinThreshold = 20; // A cada 20 moedas ganha 1 vida
    }

    addCoins(amount = 1) {
        this.coins += amount;
        this.score += amount * 10;

        // Verifica se atingiu a meta para ganhar vida extra
        if (this.coins >= this.nextLifeCoinThreshold) {
            this.lives++;
            this.nextLifeCoinThreshold += 20; // Próxima vida com +20 moedas
        }
    }

    takeDamage(amount = 20) { // Padrão de 20 de dano por ataque (5 ataques totalizam 100 de HP)
        this.health = Math.max(0, this.health - amount);
        if (this.health <= 0) {
            return this.loseLife();
        }
        return false; // Retorna true se deu Game Over
    }

    loseLife() {
        this.lives--;
        this.health = this.maxHealth; // Restaura o HP para a próxima vida
        return this.lives < 0; // Retorna true se as vidas esgotaram (Game Over)
    }

    heal(amount) {
        this.health = Math.min(this.maxHealth, this.health + amount);
    }

    addItem(item) {
        this.items.push(item);
    }

    hasItem(itemName) {
        this.items.includes(itemName);
    }
}