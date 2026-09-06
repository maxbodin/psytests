const sectionTemplate = document.getElementById('section-template');
const testTemplate = document.getElementById('test-template');
const sectionsContainer = document.getElementById('sections-container');
const form = document.getElementById('chart-form');
const addSectionBtn = document.getElementById('add-section-btn');
const errorBanner = document.getElementById('error-banner');
const resultCard = document.getElementById('result-card');
const chartPreview = document.getElementById('chart-preview');
const downloadBtn = document.getElementById('download-btn');
const loadingCard = document.getElementById('loading-card');
const loadingFill = document.getElementById('loading-fill');
const loadingStatus = document.getElementById('loading-status');
const submitButton = form.querySelector('button[type="submit"]');

let loadingInterval = null;
let loadingProgress = 0;

function scrollToElement(element) {
    element.scrollIntoView({ behavior: 'smooth', block: 'center' });
}

function setLoadingProgress(progressValue) {
    loadingProgress = Math.max(0, Math.min(100, progressValue));
    loadingFill.style.width = `${loadingProgress}%`;
    loadingFill.parentElement.setAttribute('aria-valuenow', String(Math.round(loadingProgress)));
    loadingStatus.textContent = `Génération du graphe... ${Math.round(loadingProgress)}%`;
}

function stopLoadingTimer() {
    if (!loadingInterval) {
        return;
    }

    clearInterval(loadingInterval);
    loadingInterval = null;
}

function startLoadingState() {
    stopLoadingTimer();
    loadingCard.hidden = false;
    setLoadingProgress(8);
    submitButton.disabled = true;
    submitButton.textContent = 'Génération...';
    scrollToElement(loadingCard);

    loadingInterval = setInterval(() => {
        if (loadingProgress >= 92) {
            return;
        }
        setLoadingProgress(loadingProgress + 4);
    }, 170);
}

function completeLoadingState() {
    stopLoadingTimer();
    setLoadingProgress(100);
    loadingStatus.textContent = 'Graphe prêt.';

    setTimeout(() => {
        loadingCard.hidden = true;
        setLoadingProgress(0);
    }, 220);
}

function resetLoadingState() {
    stopLoadingTimer();
    loadingCard.hidden = true;
    setLoadingProgress(0);
    loadingStatus.textContent = 'Préparation du graphe...';
    submitButton.disabled = false;
    submitButton.textContent = 'Générer le graphe';
}

function showError(message) {
    errorBanner.textContent = message;
    errorBanner.hidden = false;
}

function clearError() {
    errorBanner.hidden = true;
    errorBanner.textContent = '';
}

function createTestRow(name = '', score = '') {
    const fragment = testTemplate.content.cloneNode(true);
    const row = fragment.querySelector('.test-row');

    row.querySelector('.test-name').value = name;
    row.querySelector('.test-score').value = score;
    row.querySelector('.test-score').addEventListener('input', () => {
        updateChartMaxScore();
    });

    row.querySelector('.remove-test-btn').addEventListener('click', () => {
        const testsContainer = row.closest('.tests-container');
        row.remove();

        if (!testsContainer.querySelector('.test-row')) {
            testsContainer.append(createTestRow());
        }
    });

    return row;
}

function createSection(name = '', tests = [{ name: '', score: '' }]) {
    const fragment = sectionTemplate.content.cloneNode(true);
    const section = fragment.querySelector('.section-block');
    const testsContainer = section.querySelector('.tests-container');

    section.querySelector('.section-name').value = name;

    tests.forEach((test) => {
        testsContainer.append(createTestRow(test.name, test.score));
    });

    section.querySelector('.add-test-btn').addEventListener('click', () => {
        testsContainer.append(createTestRow());
    });

    section.querySelector('.remove-section-btn').addEventListener('click', () => {
        section.remove();
        if (!sectionsContainer.querySelector('.section-block')) {
            sectionsContainer.append(createSection());
        }
    });

    return section;
}

function updateChartMaxScore() {
    const maxScoreField = document.getElementById('chart-max-score');
    const values = Array.from(document.querySelectorAll('.test-score'))
        .map((input) => Number.parseFloat(input.value))
        .filter((value) => Number.isFinite(value));

    if (!values.length || !maxScoreField) {
        return;
    }

    const maxEnteredScore = Math.max(...values);
    const currentMaxValue = Number.parseFloat(maxScoreField.value);

    if (!Number.isFinite(currentMaxValue) || maxEnteredScore > currentMaxValue) {
        maxScoreField.value = String(maxEnteredScore);
    }
}

function collectPayload() {
    const sections = Array.from(document.querySelectorAll('.section-block')).map((sectionEl) => {
        const sectionName = sectionEl.querySelector('.section-name').value.trim();
        const tests = Array.from(sectionEl.querySelectorAll('.test-row')).map((testEl) => ({
            name: testEl.querySelector('.test-name').value.trim(),
            score: Number(testEl.querySelector('.test-score').value),
        }));

        return {
            name: sectionName,
            tests,
        };
    });

    return {
        title: document.getElementById('chart-title').value.trim(),
        min_score: Number(document.getElementById('chart-min-score').value),
        max_score: Number(document.getElementById('chart-max-score').value),
        sections,
    };
}

async function generateChart(payload) {
    const response = await fetch('/api/chart', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
    });

    const data = await response.json();
    if (!response.ok) {
        throw new Error(data.error || 'Unable to generate chart.');
    }
    return data;
}

addSectionBtn.addEventListener('click', () => {
    sectionsContainer.append(createSection());
});

form.addEventListener('submit', async (event) => {
    event.preventDefault();
    clearError();
    startLoadingState();
    resultCard.hidden = true;

    try {
        const payload = collectPayload();
        const data = await generateChart(payload);

        chartPreview.src = data.imageDataUrl;
        downloadBtn.href = data.downloadUrl;
        downloadBtn.download = data.filename;
        resultCard.hidden = false;
        completeLoadingState();
        submitButton.disabled = false;
        submitButton.textContent = 'Générer le graphe';
        scrollToElement(resultCard);
    } catch (error) {
        resetLoadingState();
        showError(error.message);
    }
});

sectionsContainer.append(
    createSection('Compréhension verbale', [
        { name: 'INF', score: 9 },
        { name: 'SIM', score: 12 },
    ]),
    createSection('Visuospatial', [
        { name: 'CUB', score: 10 },
        { name: 'PUZ', score: 10 },
    ]),
    createSection('Raisonnement fluide', [
        { name: 'MAT', score: 10 },
        { name: 'IDC', score: 12 },
    ]),
    createSection('Mémoire de travail', [
        { name: 'RI', score: 8 },
        { name: 'MS', score: 10 },
    ]),
    createSection('Vitesse de traitement', [
        { name: 'SYM', score: 7 },
        { name: 'BAR', score: 10 },
    ])
);