/**
 * car-bg.js
 * Animated futuristic racing highway background with perspective track lines,
 * neon speed streaks, and turbo-boost launch support.
 */
(function () {
    'use strict';

    const canvas = document.getElementById('race-canvas');
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    let width = window.innerWidth;
    let height = window.innerHeight;
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    let turboMultiplier = 1;
    let gridOffset = 0;

    function resize() {
        width = window.innerWidth;
        height = window.innerHeight;
        canvas.width = width * dpr;
        canvas.height = height * dpr;
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }

    resize();
    window.addEventListener('resize', resize);

    // Horizontal neon speed lines
    const streakCount = 46;
    const streaks = [];
    for (let i = 0; i < streakCount; i++) {
        streaks.push({
            x: Math.random() * width,
            y: Math.random() * height,
            len: Math.random() * 140 + 40,
            speed: Math.random() * 7 + 3.5,
            alpha: Math.random() * 0.45 + 0.12,
            color: i % 2 === 0 ? '56, 189, 248' : '139, 92, 246',
            thickness: Math.random() * 1.8 + 0.6,
        });
    }

    window.triggerRaceTurbo = function () {
        turboMultiplier = 5.5;
    };

    function drawRoadGrid(horizonY) {
        ctx.save();
        // Horizon glow
        const grad = ctx.createLinearGradient(0, horizonY - 90, 0, height);
        grad.addColorStop(0, 'rgba(37, 99, 235, 0)');
        grad.addColorStop(0.22, 'rgba(56, 189, 248, 0.11)');
        grad.addColorStop(1, 'rgba(124, 58, 237, 0.18)');
        ctx.fillStyle = grad;
        ctx.fillRect(0, horizonY, width, height - horizonY);

        // Perspective radiating lane lines
        const centerX = width * 0.5;
        const laneCount = 12;
        ctx.strokeStyle = 'rgba(56, 189, 248, 0.18)';
        ctx.lineWidth = 1;
        for (let i = -laneCount; i <= laneCount; i++) {
            ctx.beginPath();
            ctx.moveTo(centerX + i * 28, horizonY);
            ctx.lineTo(centerX + i * 190, height);
            ctx.stroke();
        }

        // Moving horizontal perspective road bars
        gridOffset = (gridOffset + 0.018 * turboMultiplier) % 1;
        for (let row = 0; row < 10; row++) {
            const t = (row / 10 + gridOffset / 10) % 1;
            const y = horizonY + Math.pow(t, 2.2) * (height - horizonY);
            ctx.beginPath();
            ctx.moveTo(0, y);
            ctx.lineTo(width, y);
            ctx.strokeStyle = `rgba(167, 139, 250, ${0.08 + t * 0.24})`;
            ctx.lineWidth = 1 + t * 1.2;
            ctx.stroke();
        }
        ctx.restore();
    }

    function animate() {
        if (!document.hidden) {
            ctx.clearRect(0, 0, width, height);
            const horizonY = height * 0.64;

            drawRoadGrid(horizonY);

            // Draw high-speed neon streaks
            for (let i = 0; i < streaks.length; i++) {
                const s = streaks[i];
                s.x -= s.speed * turboMultiplier;
                if (s.x + s.len < 0) {
                    s.x = width + Math.random() * 120;
                    s.y = Math.random() * height;
                }

                const lineGrad = ctx.createLinearGradient(s.x, s.y, s.x + s.len, s.y);
                lineGrad.addColorStop(0, `rgba(${s.color}, 0)`);
                lineGrad.addColorStop(0.5, `rgba(${s.color}, ${s.alpha})`);
                lineGrad.addColorStop(1, `rgba(${s.color}, 0)`);

                ctx.beginPath();
                ctx.moveTo(s.x, s.y);
                ctx.lineTo(s.x + s.len, s.y);
                ctx.strokeStyle = lineGrad;
                ctx.lineWidth = s.thickness;
                ctx.stroke();
            }
        }
        requestAnimationFrame(animate);
    }

    animate();
})();
