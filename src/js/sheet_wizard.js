// src/js/sheet_wizard.js - Assistente de criação de personagens D&D 2024 em 5 passos

(function (root, factory) {
  if (typeof module === 'object' && module.exports) {
    module.exports = factory();
  } else {
    root.D1SheetWizard = factory();
  }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  function generateUUID() {
    if (typeof crypto !== 'undefined' && crypto.randomUUID) {
      return crypto.randomUUID();
    }
    return 'char-' + Date.now().toString(36) + '-' + Math.random().toString(36).slice(2, 9);
  }

  function createBlankCharacter2024(catalog) {
    const defaultClass = catalog ? catalog.findClass('classe-guerreiro') : null;
    const defaultSpecies = catalog ? catalog.findSpecies('species-humano') : null;
    const defaultBg = catalog ? catalog.findBackground('bg-soldado') : null;

    return {
      id: generateUUID(),
      meta: {
        schemaVersion: 'v2',
        edition: '2024',
        createdAt: new Date().toISOString(),
        updatedAt: new Date().toISOString()
      },
      identity: {
        name: '',
        playerName: '',
        className: defaultClass?.name || 'Guerreiro',
        level: 1,
        ruleset: '2024',
        alignment: 'Neutro e Bom'
      },
      build: {
        classId: defaultClass?.id || 'classe-guerreiro',
        subclassId: null,
        speciesId: defaultSpecies?.id || 'species-humano',
        subspeciesId: null,
        backgroundId: defaultBg?.id || 'bg-soldado',
        baseScores: { str: 15, dex: 14, con: 13, int: 10, wis: 12, cha: 8 },
        backgroundBonuses: { str: 2, con: 1 },
        proficientSkills: ['athletics', 'intimidation'],
        expertiseSkills: [],
        feats: ['feat-atacante-selvagem'],
        levelHistory: []
      },
      inventory: [
        {
          instanceId: 'inst-item-1',
          entityId: 'livro-do-jogador-arma-espada-curta',
          name: 'Espada curta',
          quantity: 1,
          equipped: true
        },
        {
          instanceId: 'inst-item-2',
          entityId: 'livro-do-jogador-equipamento-roupas-de-viajante',
          name: 'Roupas militares de viagem',
          quantity: 1,
          equipped: true
        }
      ],
      spells: [],
      session: {
        hp: {
          current: 11, // 10 + 1 (CON mod)
          temp: 0
        },
        hitDice: {
          spent: 0,
          total: 1
        },
        deathSaves: { successes: 0, failures: 0 },
        conditions: [],
        concentration: null,
        spellSlotsExpended: {}
      },
      narrative: {
        personality: '',
        ideals: '',
        bonds: '',
        flaws: '',
        backstory: ''
      },
      dmOverrides: []
    };
  }

  function applyBackgroundChoices(character, backgroundId, bonusMode, bonuses, catalog) {
    if (!catalog) return;
    const bg = catalog.findBackground(backgroundId);
    if (!bg) return;

    character.build.backgroundId = bg.id;

    // Atualiza bônus de atributos (+2/+1 ou +1/+1/+1)
    character.build.backgroundBonuses = bonuses || {};

    // Atualiza talento de origem
    if (bg.originFeatId) {
      character.build.feats = [bg.originFeatId];
    }

    // Aplica perícias de antecedente
    if (Array.isArray(bg.skills)) {
      character.build.proficientSkills = [...new Set([...(character.build.proficientSkills || []), ...bg.skills])];
    }

    // Aplica equipamentos iniciais estruturados com IDs reais do Arsenal
    if (Array.isArray(bg.equipmentGrants)) {
      character.inventory = bg.equipmentGrants.map((eq, idx) => ({
        instanceId: `inst-bg-${idx}-${Date.now()}`,
        entityId: eq.entityId,
        name: eq.name,
        quantity: eq.quantity || 1,
        equipped: true
      }));
    }
  }

  return {
    createBlankCharacter2024,
    applyBackgroundChoices
  };
});
