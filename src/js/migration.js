// src/js/migration.js - Migrador seguro V1 -> V2 e validador de importação

(function (root, factory) {
  if (typeof module === 'object' && module.exports) {
    module.exports = factory();
  } else {
    root.D1Migration = factory();
  }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  function generateUUID() {
    if (typeof crypto !== 'undefined' && crypto.randomUUID) {
      return crypto.randomUUID();
    }
    return 'inst-' + Date.now().toString(36) + '-' + Math.random().toString(36).slice(2, 9);
  }

  function migrateV1ToV2(legacySheet, catalog) {
    if (!legacySheet) return null;
    if (legacySheet.meta?.schemaVersion === 'v2') {
      return legacySheet; // Já é V2
    }

    const now = new Date().toISOString();
    const id = legacySheet.id || generateUUID();
    const level = Math.max(1, Math.min(20, Number(legacySheet.identity?.level) || 1));

    // 1. Identidade
    const identity = {
      name: legacySheet.identity?.name || 'Sem nome',
      className: legacySheet.identity?.className || 'Guerreiro',
      level,
      ruleset: legacySheet.identity?.ruleset || '2024',
      playerName: legacySheet.identity?.playerName || '',
      alignment: legacySheet.narrative?.alignment || ''
    };

    // 2. Mapeamento de Entidades
    const rawClass = legacySheet.identity?.className || '';
    const rawSpecies = legacySheet.origin?.species || legacySheet.origin?.race || '';
    const rawBg = legacySheet.origin?.background || '';

    const resolvedClass = catalog ? catalog.findClass(rawClass) : null;
    const resolvedSpecies = catalog ? catalog.findSpecies(rawSpecies) : null;
    const resolvedBg = catalog ? catalog.findBackground(rawBg) : null;

    // 3. Atributos
    const baseScores = {
      str: 10, dex: 10, con: 10, int: 10, wis: 10, cha: 10
    };
    if (legacySheet.abilities) {
      Object.keys(baseScores).forEach(k => {
        const val = legacySheet.abilities[k];
        if (typeof val === 'object' && val !== null) {
          baseScores[k] = Number(val.base || val.total) || 10;
        } else if (typeof val === 'number') {
          baseScores[k] = val;
        }
      });
    }

    // 4. Inventário e Instâncias
    const inventory = [];
    const rawEquip = legacySheet.equipment || legacySheet.inventory || [];
    rawEquip.forEach(item => {
      const itemName = item.nome || item.name || '';
      const resolved = catalog ? catalog.findItem(item.entityId || itemName) : null;
      inventory.push({
        instanceId: item.instanceId || generateUUID(),
        entityId: resolved?.id || item.entityId || ('custom-' + itemName.toLowerCase().replace(/[^a-z0-9]+/g, '-')),
        name: itemName || resolved?.nome || 'Item',
        quantity: Math.max(1, Number(item.quantity) || 1),
        equipped: Boolean(item.equipped),
        customNotes: item.notes || item.customNotes || ''
      });
    });

    // 5. Magias
    const spells = [];
    const rawSpells = legacySheet.spells || [];
    rawSpells.forEach(sp => {
      const spName = sp.nome || sp.name || (typeof sp === 'string' ? sp : '');
      const resolved = catalog ? catalog.findSpell(sp.entityId || spName) : null;
      spells.push({
        entityId: resolved?.id || sp.entityId || ('custom-' + spName.toLowerCase().replace(/[^a-z0-9]+/g, '-')),
        name: spName || resolved?.nome || 'Magia',
        prepared: Boolean(sp.prepared),
        origin: sp.origin || 'class'
      });
    });

    // 6. Sessão
    const session = {
      hp: {
        current: Number(legacySheet.combat?.hpCurrent) || 10,
        maxOverride: Number(legacySheet.combat?.hpMax) || null,
        temp: Number(legacySheet.combat?.hpTemp) || 0
      },
      hitDice: {
        spent: Number(legacySheet.combat?.hitDiceSpent) || 0,
        total: level
      },
      deathSaves: {
        successes: Number(legacySheet.combat?.deathSaves?.successes) || 0,
        failures: Number(legacySheet.combat?.deathSaves?.failures) || 0
      },
      conditions: [],
      concentration: null,
      spellSlotsExpended: legacySheet.combat?.spellSlotsExpended || {}
    };

    // 7. Dados Legados não resolvidos (para garantir zero perda de dados)
    const unresolvedLegacyData = {
      originalV1: {
        narrative: legacySheet.narrative,
        notes: legacySheet.notes,
        customFeatures: legacySheet.features
      }
    };

    return {
      id,
      meta: {
        schemaVersion: 'v2',
        edition: '2024',
        createdAt: legacySheet.createdAt || now,
        updatedAt: now,
        migratedFrom: 'v1'
      },
      identity,
      build: {
        speciesId: resolvedSpecies?.id || 'species-humano',
        subspeciesId: legacySheet.origin?.subrace || null,
        classId: resolvedClass?.id || 'classe-guerreiro',
        subclassId: legacySheet.identity?.subclassId || null,
        backgroundId: resolvedBg?.id || 'bg-soldado',
        baseScores,
        backgroundBonuses: legacySheet.origin?.backgroundBonuses || {},
        proficientSkills: legacySheet.proficiencies?.skills || [],
        expertiseSkills: legacySheet.proficiencies?.expertise || [],
        feats: legacySheet.feats || [],
        levelHistory: legacySheet.levelHistory || []
      },
      inventory,
      spells,
      session,
      dmOverrides: legacySheet.dmOverrides || [],
      unresolvedLegacyData
    };
  }

  function validateImportJson(rawText) {
    if (!rawText || typeof rawText !== 'string') {
      throw new Error('Arquivo de importação vazio.');
    }
    const data = JSON.parse(rawText);
    if (!data || typeof data !== 'object') {
      throw new Error('JSON importado deve ser um objeto.');
    }
    if (!data.id && !data.identity) {
      throw new Error('Estrutura de ficha inválida: campos essenciais ausentes.');
    }
    return data;
  }

  return {
    migrateV1ToV2,
    validateImportJson
  };
});
