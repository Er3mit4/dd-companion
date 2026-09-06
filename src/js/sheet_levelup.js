// src/js/sheet_levelup.js - Assistente de evolução atômico do nível 1 ao 20 com prévia e reversão

(function (root, factory) {
  if (typeof module === 'object' && module.exports) {
    module.exports = factory();
  } else {
    root.D1LevelUp = factory();
  }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  function prepareLevelUp(character, catalog) {
    const currentLevel = Math.max(1, Math.min(19, Number(character.identity?.level) || 1));
    const nextLevel = currentLevel + 1;
    const classDef = catalog ? (catalog.findClass(character.build?.classId) || catalog.findClass(character.identity?.className)) : null;
    const hitDie = classDef?.hitDie || 10;
    const fixedHp = Math.floor(hitDie / 2) + 1;

    // Regra 2024: Todas as classes desbloqueiam subclasse no Nível 3!
    const requiresSubclass = nextLevel >= 3 && !character.build?.subclassId && !character.identity?.subclass;
    const availableSubclasses = classDef?.subclasses || [];

    // ASIs / Talentos nos níveis 4, 8, 12, 16, 19
    const isAsiLevel = [4, 8, 12, 16, 19].includes(nextLevel);

    return {
      currentLevel,
      nextLevel,
      className: classDef?.name || character.identity?.className || 'Classe',
      hitDie,
      fixedHp,
      requiresSubclass,
      availableSubclasses,
      isAsiLevel,
      availableFeats: catalog ? catalog.getFeatsList('general') : []
    };
  }

  function applyLevelUp(character, choices, catalog) {
    const currentLevel = Math.max(1, Number(character.identity?.level) || 1);
    const nextLevel = currentLevel + 1;
    if (nextLevel > 20) {
      throw new Error('O nível máximo é 20.');
    }

    const classDef = catalog ? (catalog.findClass(character.build?.classId) || catalog.findClass(character.identity?.className)) : null;
    const hitDie = classDef?.hitDie || 10;
    const hpGain = choices.hpMode === 'roll' ? (Number(choices.hpRoll) || Math.floor(hitDie / 2) + 1) : Math.floor(hitDie / 2) + 1;

    if (!character.build) character.build = {};
    if (!character.build.levelHistory) character.build.levelHistory = [];

    const historyEntry = {
      level: nextLevel,
      hpGain,
      subclassChosen: choices.subclassId || null,
      abilityIncreases: choices.abilityIncreases || null,
      featChosen: choices.featId || null,
      timestamp: new Date().toISOString()
    };

    // Aplica subclasse se selecionada
    if (choices.subclassId) {
      character.build.subclassId = choices.subclassId;
      const subCard = catalog ? catalog.findSubclass(choices.subclassId) : null;
      character.identity.subclass = subCard?.name || choices.subclassId;
    }

    // Aplica talento se selecionado
    if (choices.featId) {
      if (!character.build.feats) character.build.feats = [];
      character.build.feats.push(choices.featId);
    }

    // Registra entrada no histórico de níveis
    character.build.levelHistory.push(historyEntry);

    // Atualiza nível na identidade
    character.identity.level = nextLevel;

    // Atualiza dados de vida totais
    if (!character.session) character.session = {};
    if (!character.session.hitDice) character.session.hitDice = { spent: 0, total: currentLevel };
    character.session.hitDice.total = nextLevel;

    return {
      success: true,
      newLevel: nextLevel,
      historyEntry
    };
  }

  function canUndoLastLevel(character) {
    const level = Number(character.identity?.level) || 1;
    return level > 1 && Array.isArray(character.build?.levelHistory) && character.build.levelHistory.length > 0;
  }

  function undoLastLevel(character) {
    if (!canUndoLastLevel(character)) {
      throw new Error('Não é possível desfazer: o personagem já está no nível 1.');
    }

    const lastEntry = character.build.levelHistory.pop();
    const previousLevel = character.identity.level - 1;
    character.identity.level = previousLevel;

    // Se a subclasse foi escolhida neste nível, desfaz
    if (lastEntry.subclassChosen && (character.build.subclassId === lastEntry.subclassChosen || character.identity.subclass === lastEntry.subclassChosen)) {
      character.build.subclassId = null;
      character.identity.subclass = '';
    }

    // Se um talento foi escolhido neste nível, remove
    if (lastEntry.featChosen && Array.isArray(character.build.feats)) {
      const idx = character.build.feats.lastIndexOf(lastEntry.featChosen);
      if (idx >= 0) character.build.feats.splice(idx, 1);
    }

    if (character.session?.hitDice) {
      character.session.hitDice.total = previousLevel;
      character.session.hitDice.spent = Math.min(character.session.hitDice.spent || 0, previousLevel);
    }

    return {
      success: true,
      revertedToLevel: previousLevel,
      undoneEntry: lastEntry
    };
  }

  return {
    prepareLevelUp,
    applyLevelUp,
    canUndoLastLevel,
    undoLastLevel
  };
});
