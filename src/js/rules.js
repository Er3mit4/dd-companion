// src/js/rules.js - Motor funcional puro de regras D&D 5e (2024)

(function (root, factory) {
  if (typeof module === 'object' && module.exports) {
    module.exports = factory();
  } else {
    root.D1Rules = factory();
  }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  const LEVEL_XP_TABLE = [
    0, 300, 900, 2700, 6500, 14000, 23000, 34000, 48000, 64000,
    85000, 100000, 120000, 140000, 165000, 195000, 225000, 265000, 305000, 355000
  ];

  const SPELL_SLOTS_FULL_CASTER = [
    [2, 0, 0, 0, 0, 0, 0, 0, 0], // Lv 1
    [3, 0, 0, 0, 0, 0, 0, 0, 0], // Lv 2
    [4, 2, 0, 0, 0, 0, 0, 0, 0], // Lv 3
    [4, 3, 0, 0, 0, 0, 0, 0, 0], // Lv 4
    [4, 3, 2, 0, 0, 0, 0, 0, 0], // Lv 5
    [4, 3, 3, 0, 0, 0, 0, 0, 0], // Lv 6
    [4, 3, 3, 1, 0, 0, 0, 0, 0], // Lv 7
    [4, 3, 3, 2, 0, 0, 0, 0, 0], // Lv 8
    [4, 3, 3, 3, 1, 0, 0, 0, 0], // Lv 9
    [4, 3, 3, 3, 2, 0, 0, 0, 0], // Lv 10
    [4, 3, 3, 3, 2, 1, 0, 0, 0], // Lv 11
    [4, 3, 3, 3, 2, 1, 0, 0, 0], // Lv 12
    [4, 3, 3, 3, 2, 1, 1, 0, 0], // Lv 13
    [4, 3, 3, 3, 2, 1, 1, 0, 0], // Lv 14
    [4, 3, 3, 3, 2, 1, 1, 1, 0], // Lv 15
    [4, 3, 3, 3, 2, 1, 1, 1, 0], // Lv 16
    [4, 3, 3, 3, 2, 1, 1, 1, 1], // Lv 17
    [4, 3, 3, 3, 3, 1, 1, 1, 1], // Lv 18
    [4, 3, 3, 3, 3, 2, 1, 1, 1], // Lv 19
    [4, 3, 3, 3, 3, 2, 2, 1, 1]  // Lv 20
  ];

  const SPELL_SLOTS_HALF_CASTER_2024 = [
    [2, 0, 0, 0, 0], // Lv 1 (Paladino e Guardião começam conjurando em 2024!)
    [2, 0, 0, 0, 0], // Lv 2
    [3, 0, 0, 0, 0], // Lv 3
    [3, 0, 0, 0, 0], // Lv 4
    [4, 2, 0, 0, 0], // Lv 5
    [4, 2, 0, 0, 0], // Lv 6
    [4, 3, 0, 0, 0], // Lv 7
    [4, 3, 0, 0, 0], // Lv 8
    [4, 3, 2, 0, 0], // Lv 9
    [4, 3, 2, 0, 0], // Lv 10
    [4, 3, 3, 0, 0], // Lv 11
    [4, 3, 3, 0, 0], // Lv 12
    [4, 3, 3, 1, 0], // Lv 13
    [4, 3, 3, 1, 0], // Lv 14
    [4, 3, 3, 2, 0], // Lv 15
    [4, 3, 3, 2, 0], // Lv 16
    [4, 3, 3, 3, 1], // Lv 17
    [4, 3, 3, 3, 1], // Lv 18
    [4, 3, 3, 3, 2], // Lv 19
    [4, 3, 3, 3, 2]  // Lv 20
  ];

  function abilityModifier(score) {
    const s = Number(score) || 10;
    return Math.floor((s - 10) / 2);
  }

  function proficiencyBonus(level) {
    const lv = Math.max(1, Math.min(20, Number(level) || 1));
    return Math.floor((lv - 1) / 4) + 2;
  }

  function xpForLevel(level) {
    const lv = Math.max(1, Math.min(20, Number(level) || 1));
    return LEVEL_XP_TABLE[lv - 1];
  }

  function computeAttributes(character) {
    const base = {
      str: Number(character.build?.baseScores?.str) || 10,
      dex: Number(character.build?.baseScores?.dex) || 10,
      con: Number(character.build?.baseScores?.con) || 10,
      int: Number(character.build?.baseScores?.int) || 10,
      wis: Number(character.build?.baseScores?.wis) || 10,
      cha: Number(character.build?.baseScores?.cha) || 10
    };

    // Bônus de Antecedente (+2/+1 ou +1/+1/+1)
    const bgBonuses = character.build?.backgroundBonuses || {};
    Object.keys(base).forEach(stat => {
      base[stat] += Number(bgBonuses[stat]) || 0;
    });

    // Melhorias de nível (ASIs / Feats)
    const levelHistory = character.build?.levelHistory || [];
    levelHistory.forEach(step => {
      if (step.abilityIncreases) {
        Object.keys(step.abilityIncreases).forEach(stat => {
          if (base[stat] !== undefined) {
            base[stat] += Number(step.abilityIncreases[stat]) || 0;
          }
        });
      }
    });

    // Overrides explícitos do Mestre
    const dmOverrides = character.dmOverrides || [];
    dmOverrides.forEach(ov => {
      if (ov.field && ov.field.startsWith('abilities.') && base[ov.field.slice(10)] !== undefined) {
        base[ov.field.slice(10)] = Number(ov.value) || base[ov.field.slice(10)];
      }
    });

    // Teto de 20 (regras padrão de D&D 2024 antes de dádivas épicas)
    const capped = {};
    Object.keys(base).forEach(stat => {
      capped[stat] = Math.max(1, Math.min(30, base[stat]));
    });

    return capped;
  }

  function computeDerivedStats(character, catalog) {
    const level = Math.max(1, Math.min(20, Number(character.identity?.level) || 1));
    const prof = proficiencyBonus(level);
    const attributes = computeAttributes(character);
    const modifiers = {};
    Object.keys(attributes).forEach(stat => {
      modifiers[stat] = abilityModifier(attributes[stat]);
    });

    // Carrega definições do catálogo
    const classDef = catalog ? catalog.findClass(character.build?.classId) : null;
    const speciesDef = catalog ? catalog.findSpecies(character.build?.speciesId) : null;
    const backgroundDef = catalog ? catalog.findBackground(character.build?.backgroundId) : null;

    // Salvaguardas com Proficiência
    const classSaves = classDef?.savingThrows || ['str', 'con'];
    const savingThrows = {};
    ['str', 'dex', 'con', 'int', 'wis', 'cha'].forEach(stat => {
      const isProf = classSaves.includes(stat) || (character.build?.customSavingThrows || []).includes(stat);
      savingThrows[stat] = {
        proficient: isProf,
        modifier: modifiers[stat] + (isProf ? prof : 0)
      };
    });

    // Perícias
    const proficientSkills = new Set(character.build?.proficientSkills || []);
    (backgroundDef?.skills || []).forEach(s => proficientSkills.add(s));
    const expertiseSkills = new Set(character.build?.expertiseSkills || []);

    const skillAbilityMap = {
      acrobatics: 'dex', animalHandling: 'wis', arcana: 'int', athletics: 'str',
      deception: 'cha', history: 'int', insight: 'wis', intimidation: 'cha',
      investigation: 'int', medicine: 'wis', nature: 'int', perception: 'wis',
      performance: 'cha', persuasion: 'cha', religion: 'int', sleightOfHand: 'dex',
      stealth: 'dex', survival: 'wis'
    };

    const skills = {};
    Object.keys(skillAbilityMap).forEach(sKey => {
      const stat = skillAbilityMap[sKey];
      const isExpert = expertiseSkills.has(sKey);
      const isProf = isExpert || proficientSkills.has(sKey);
      const bonus = modifiers[stat] + (isExpert ? prof * 2 : (isProf ? prof : 0));
      skills[sKey] = {
        proficient: isProf,
        expertise: isExpert,
        ability: stat,
        bonus
      };
    });

    // Sentidos Passivos (10 + bônus de perícia)
    const passivePerception = 10 + (skills.perception?.bonus || modifiers.wis);
    const passiveInvestigation = 10 + (skills.investigation?.bonus || modifiers.int);
    const passiveInsight = 10 + (skills.insight?.bonus || modifiers.wis);

    // Iniciativa (DES mod + Alerta)
    const hasAlert = (character.build?.feats || []).includes('feat-alerta') ||
      backgroundDef?.originFeatId === 'feat-alerta';
    const initiative = modifiers.dex + (hasAlert ? prof : 0);

    // Deslocamento (Velocidade)
    let speed = speciesDef?.speed || 9.0;
    if (speciesDef?.id === 'species-golias') speed = 10.5;

    // Equipamento e Armadura
    const inventory = character.inventory || [];
    let equippedArmor = null;
    let equippedShield = null;
    const equippedWeapons = [];

    inventory.forEach(entry => {
      if (!entry.equipped) return;
      const itemCard = catalog ? catalog.findItem(entry.entityId) : null;
      if (!itemCard) return;

      const cat = String(itemCard.categoria || '').toLowerCase();
      const tipo = String(itemCard.tipo || '').toLowerCase();
      const nome = String(itemCard.nome || itemCard.name || '').toLowerCase();

      if (nome.includes('escudo') || tipo.includes('escudo')) {
        equippedShield = { ...itemCard, instanceId: entry.instanceId };
      } else if (cat.includes('armadura') || (itemCard.ca && !itemCard.ca.includes('+'))) {
        equippedArmor = { ...itemCard, instanceId: entry.instanceId };
      } else if (cat.includes('arma') || itemCard.dano) {
        equippedWeapons.push({ ...itemCard, instanceId: entry.instanceId, quantity: entry.quantity || 1 });
      }
    });

    // Cálculo da CA (Classe de Armadura)
    let baseAc = 10 + modifiers.dex;
    let acFormulaName = 'Sem armadura (10 + DES)';

    const isBarbarian = classDef?.id === 'classe-barbaro';
    const isMonk = classDef?.id === 'classe-monge';

    if (!equippedArmor) {
      if (isBarbarian) {
        baseAc = 10 + modifiers.dex + modifiers.con;
        acFormulaName = 'Defesa Sem Armadura (Bárbaro: 10 + DES + CON)';
      } else if (isMonk && !equippedShield) {
        baseAc = 10 + modifiers.dex + modifiers.wis;
        acFormulaName = 'Defesa Sem Armadura (Monge: 10 + DES + SAB)';
      }
    } else {
      const caVal = parseInt(equippedArmor.ca, 10) || 11;
      const armorType = String(equippedArmor.tipo || '').toLowerCase();
      if (armorType.includes('pesada')) {
        baseAc = caVal;
        acFormulaName = `Armadura Pesada (${caVal})`;
      } else if (armorType.includes('media') || armorType.includes('média')) {
        baseAc = caVal + Math.min(2, modifiers.dex);
        acFormulaName = `Armadura Média (${caVal} + min(2, DES))`;
      } else {
        baseAc = caVal + modifiers.dex;
        acFormulaName = `Armadura Leve (${caVal} + DES)`;
      }
    }

    if (equippedShield) {
      baseAc += 2;
      acFormulaName += ' + Escudo (+2)';
    }

    const armorClass = baseAc;

    // Cálculo de Pontos de Vida Máximos (PV)
    const hitDie = classDef?.hitDie || 10;
    const conMod = modifiers.con;
    const hasTough = (character.build?.feats || []).includes('feat-robusto') ||
      backgroundDef?.originFeatId === 'feat-robusto';
    const hasDwarfToughness = speciesDef?.id === 'species-anao';

    let hpMax = hitDie + conMod; // Nível 1
    const fixedHpPerLevel = Math.floor(hitDie / 2) + 1; // Ex: d12->7, d10->6, d8->5, d6->4

    const levelHistory = character.build?.levelHistory || [];
    for (let lv = 2; lv <= level; lv++) {
      const step = levelHistory[lv - 1];
      const rolled = step?.hpGain !== undefined ? Number(step.hpGain) : fixedHpPerLevel;
      hpMax += rolled + conMod;
    }

    if (hasTough) hpMax += level * 2;
    if (hasDwarfToughness) hpMax += level * 1;

    // Ataques com Armas Equipadas
    const attacks = equippedWeapons.map(weapon => {
      const isFinesse = String(weapon.propriedades || '').toLowerCase().includes('acuidade');
      const isRanged = String(weapon.tipo || '').toLowerCase().includes('distancia') ||
        String(weapon.propriedades || '').toLowerCase().includes('distância');
      const statUsed = (isFinesse || isRanged) ? (modifiers.dex > modifiers.str ? 'dex' : 'str') : 'str';
      const attackBonus = prof + modifiers[statUsed];
      const damageMod = modifiers[statUsed];
      const damageDice = weapon.dano || '1d6';
      return {
        name: weapon.nome || weapon.name,
        instanceId: weapon.instanceId,
        attackBonus,
        damageFormula: `${damageDice} ${damageMod >= 0 ? '+' : ''}${damageMod}`.trim(),
        damageType: weapon.tipo_dano || 'concussão',
        properties: weapon.propriedades || ''
      };
    });

    // Conjurador e Espaços de Magia
    let spellcasting = null;
    if (classDef?.spellcasting) {
      const scDef = classDef.spellcasting;
      const spellStat = scDef.ability || 'int';
      const spellMod = modifiers[spellStat];
      const spellSaveDc = 8 + prof + spellMod;
      const spellAttackBonus = prof + spellMod;

      let slots = [0, 0, 0, 0, 0, 0, 0, 0, 0];
      if (scDef.type === 'full') {
        slots = SPELL_SLOTS_FULL_CASTER[level - 1] || slots;
      } else if (scDef.type === 'half_2024') {
        const halfSlots = SPELL_SLOTS_HALF_CASTER_2024[level - 1] || [0, 0, 0, 0, 0];
        slots = [...halfSlots, 0, 0, 0, 0];
      } else if (scDef.type === 'pact') {
        const count = scDef.slotCount?.[level - 1] || 1;
        const slotLv = scDef.slotLevel?.[level - 1] || 1;
        slots = [0, 0, 0, 0, 0, 0, 0, 0, 0];
        slots[slotLv - 1] = count;
      }

      spellcasting = {
        ability: spellStat,
        spellSaveDc,
        spellAttackBonus,
        slots,
        cantripsKnown: scDef.cantrips?.[level - 1] || 0,
        preparedCount: scDef.prepared?.[level - 1] || 0
      };
    }

    return {
      level,
      proficiencyBonus: prof,
      attributes,
      modifiers,
      savingThrows,
      skills,
      passivePerception,
      passiveInvestigation,
      passiveInsight,
      initiative,
      speed,
      armorClass,
      acFormulaName,
      hpMax,
      attacks,
      spellcasting
    };
  }

  return {
    abilityModifier,
    proficiencyBonus,
    xpForLevel,
    computeAttributes,
    computeDerivedStats,
    LEVEL_XP_TABLE,
    SPELL_SLOTS_FULL_CASTER,
    SPELL_SLOTS_HALF_CASTER_2024
  };
});
