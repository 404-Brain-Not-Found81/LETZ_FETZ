'use strict';

function detectDelimiterAndSplit(sampleText) {
  const candidates = [
    { name: 'Komma', type: 'csv', delimiter: ',', re: null, raw: ',' },
    { name: 'Semikolon', type: 'csv', delimiter: ';', re: null, raw: ';' },
    { name: 'Pipe', type: 'plain', delimiter: null, re: /\|/, raw: '|' },
    { name: 'Tab', type: 'plain', delimiter: null, re: /\t/, raw: '\\t' },
    { name: 'Mehrere Leerzeichen', type: 'plain', delimiter: null, re: /\s{2,}/, raw: '<2+ Leer>' },
    { name: 'Ein Leerzeichen', type: 'plain', delimiter: null, re: /[ ]+/, raw: '<Leer>' }
  ];

  const lines = normalizeNewlines(sampleText)
    .split('\n')
    .filter((line) => line.trim().length > 0)
    .slice(0, 50);

  function splitLine(line, candidate) {
    if (candidate.type === 'csv') {
      return splitCSV(line, candidate.delimiter);
    }
    return line.split(candidate.re).map((cell) => cell.trim());
  }

  function scoreCandidate(candidate) {
    if (!lines.length) return -1000;

    const counts = lines.map((line) => splitLine(line, candidate).length);
    const frequencies = {};

    counts.forEach((count) => {
      frequencies[count] = (frequencies[count] || 0) + 1;
    });

    let mode = 0;
    let modeCount = 0;

    Object.entries(frequencies).forEach(([key, value]) => {
      const parsedKey = parseInt(key, 10);
      if (value > modeCount || (value === modeCount && parsedKey > mode)) {
        mode = parsedKey;
        modeCount = value;
      }
    });

    const average = counts.reduce((sum, count) => sum + count, 0) / counts.length;
    const penalty = mode === 1 ? -1000 : 0;
    return modeCount * 5 + average + penalty;
  }

  let best = candidates[0];
  let bestScore = -Infinity;

  candidates.forEach((candidate) => {
    const score = scoreCandidate(candidate);
    if (score > bestScore) {
      best = candidate;
      bestScore = score;
    }
  });

  return {
    candidate: best,
    split(line) {
      return splitLine(line, best);
    }
  };
}
