/**
 * Advanced Video Player - YouTube Style
 * Complete JavaScript implementation with modular architecture
 * 
 * @author kconect
 * @version 1.0.0
 */

class AdvancedVideoPlayer {
    constructor(containerId, options = {}) {
        this.container = document.getElementById(containerId);
        if (!this.container) {
            throw new Error(`Container with id "${containerId}" not found`);
        }

        // Configuration
        this.config = {
            src: options.src || '',
            poster: options.poster || '',
            subtitles: options.subtitles || null,
            chapters: options.chapters || [],
            qualities: options.qualities || [],
            autoplay: options.autoplay || false,
            muted: options.muted || false,
            theme: options.theme || 'dark',
            ...options
        };

        // State management
        this.state = {
            playing: false,
            currentTime: 0,
            duration: 0,
            volume: this.loadVolume(),
            muted: this.config.muted,
            playbackRate: 1,
            quality: null,
            subtitlesEnabled: false,
            subtitleSize: 'medium',
            fullscreen: false,
            theaterMode: false,
            pip: false,
            buffered: 0,
            controlsVisible: true,
            settingsOpen: false,
            currentMenu: 'main'
        };

        // Control hide timer
        this.controlsTimer = null;
        this.controlsDelay = 3000;

        // Mobile gesture detection
        this.touchStartX = 0;
        this.touchStartY = 0;
        this.touchStartTime = 0;
        this.lastTap = 0;

        // Network error recovery
        this.retryCount = 0;
        this.maxRetries = 3;
        this.retryTimeout = null;
        this.lastPlaybackPosition = 0;

        // Initialize player
        this.init();
    }

    /**
     * Initialize the player
     */
    init() {
        this.buildHTML();
        this.cacheElements();
        this.setupVideo();
        this.attachEvents();
        this.setupKeyboardShortcuts();
        this.setupMobileGestures();
        this.applyTheme();

        if (this.config.autoplay) {
            this.play();
        }
    }

    /**
     * Build player HTML structure
     */
    buildHTML() {
        this.container.className = 'advanced-player paused';
        this.container.setAttribute('data-theme', this.config.theme);

        this.container.innerHTML = `
            <!-- Video Element -->
            <video class="advanced-player__video" 
                   ${this.config.poster ? `poster="${this.config.poster}"` : ''}
                   ${this.config.muted ? 'muted' : ''}
                   playsinline>
                ${this.config.subtitles ? `<track kind="subtitles" src="${this.config.subtitles}" srclang="pt" label="Português">` : ''}
            </video>

            <!-- Loading Spinner -->
            <div class="advanced-player__loading">
                <div class="advanced-player__spinner"></div>
            </div>

            <!-- Center Play Button -->
            <div class="advanced-player__center-play">
                ${this.icons.play}
            </div>

            <!-- Mobile Gesture Indicators -->
            <div class="advanced-player__gesture-indicator left">
                ${this.icons.replay}
                <span class="advanced-player__gesture-text">-10s</span>
            </div>
            <div class="advanced-player__gesture-indicator right">
                ${this.icons.forward}
                <span class="advanced-player__gesture-text">+10s</span>
            </div>

            <!-- Controls Overlay -->
            <div class="advanced-player__overlay">
                <!-- Top Controls -->
                <div class="advanced-player__top-controls">
                    <div class="advanced-player__title">${this.config.title || ''}</div>
                    <div class="advanced-player__top-buttons">
                        <button class="advanced-player__btn advanced-player__btn--theme" aria-label="Toggle theme">
                            ${this.icons.theme}
                            <span class="advanced-player__tooltip">Tema</span>
                        </button>
                    </div>
                </div>

                <!-- Bottom Controls -->
                <div class="advanced-player__controls">
                    <!-- Timeline -->
                    <div class="advanced-player__timeline-container">
                        <div class="advanced-player__timeline">
                            <div class="advanced-player__buffer"></div>
                            <div class="advanced-player__progress">
                                <div class="advanced-player__progress-thumb"></div>
                            </div>
                            ${this.buildChapterMarkers()}
                        </div>
                        <div class="advanced-player__timeline-preview">
                            <img class="advanced-player__preview-thumbnail" alt="Preview">
                            <div class="advanced-player__preview-time">0:00</div>
                        </div>
                    </div>

                    <!-- Control Buttons -->
                    <div class="advanced-player__controls-row">
                        <!-- Play/Pause -->
                        <button class="advanced-player__btn advanced-player__btn--play" aria-label="Play">
                            ${this.icons.play}
                            <span class="advanced-player__tooltip">Reproduzir (k)</span>
                        </button>

                        <!-- Skip Backward -->
                        <button class="advanced-player__btn advanced-player__btn--skip advanced-player__btn--backward" aria-label="Backward 10s">
                            ${this.icons.replay}
                            <span class="advanced-player__tooltip">-10s (j)</span>
                        </button>

                        <!-- Skip Forward -->
                        <button class="advanced-player__btn advanced-player__btn--skip advanced-player__btn--forward" aria-label="Forward 10s">
                            ${this.icons.forward}
                            <span class="advanced-player__tooltip">+10s (l)</span>
                        </button>

                        <!-- Volume -->
                        <div class="advanced-player__volume-container">
                            <button class="advanced-player__btn advanced-player__btn--volume" aria-label="Mute">
                                ${this.icons.volumeHigh}
                                <span class="advanced-player__tooltip">Mudo (m)</span>
                            </button>
                            <div class="advanced-player__volume-slider">
                                <input type="range" class="advanced-player__slider advanced-player__slider--volume" 
                                       min="0" max="100" value="${this.state.volume * 100}" aria-label="Volume">
                            </div>
                        </div>

                        <!-- Time -->
                        <div class="advanced-player__time">
                            <span class="advanced-player__time-current">0:00</span>
                            <span class="advanced-player__time-separator">/</span>
                            <span class="advanced-player__time-duration">0:00</span>
                        </div>

                        <!-- Spacer -->
                        <div class="advanced-player__spacer"></div>

                        <!-- Subtitles -->
                        ${this.config.subtitles ? `
                        <button class="advanced-player__btn advanced-player__btn--subtitles" aria-label="Subtitles">
                            ${this.icons.subtitles}
                            <span class="advanced-player__tooltip">Legendas (c)</span>
                        </button>
                        ` : ''}

                        <!-- Settings -->
                        <button class="advanced-player__btn advanced-player__btn--settings" aria-label="Settings">
                            ${this.icons.settings}
                            <span class="advanced-player__tooltip">Configurações</span>
                        </button>

                        <!-- Mini Player (PiP) -->
                        <button class="advanced-player__btn advanced-player__btn--pip" aria-label="Mini player">
                            ${this.icons.pip}
                            <span class="advanced-player__tooltip">Miniplayer (i)</span>
                        </button>

                        <!-- Theater Mode -->
                        <button class="advanced-player__btn advanced-player__btn--theater" aria-label="Theater mode">
                            ${this.icons.theater}
                            <span class="advanced-player__tooltip">Modo teatro (t)</span>
                        </button>

                        <!-- Fullscreen -->
                        <button class="advanced-player__btn advanced-player__btn--fullscreen" aria-label="Fullscreen">
                            ${this.icons.fullscreen}
                            <span class="advanced-player__tooltip">Tela cheia (f)</span>
                        </button>
                    </div>
                </div>
            </div>

            <!-- Settings Menu -->
            <div class="advanced-player__settings-menu">
                ${this.buildSettingsMenu()}
            </div>
        `;
    }

    /**
     * Build chapter markers for timeline
     */
    buildChapterMarkers() {
        if (!this.config.chapters || this.config.chapters.length === 0) return '';

        return this.config.chapters.map(chapter => {
            const percent = (chapter.time / this.state.duration) * 100;
            return `<div class="advanced-player__chapter-marker" style="left: ${percent}%"></div>`;
        }).join('');
    }

    /**
     * Build settings menu HTML
     */
    buildSettingsMenu() {
        return `
            <div class="advanced-player__menu-panel" data-menu="main">
                <div class="advanced-player__menu-header">
                    <div class="advanced-player__menu-title">Configurações</div>
                </div>
                <ul class="advanced-player__menu-list">
                    <li class="advanced-player__menu-item" data-action="open-menu" data-target="speed">
                        <span class="advanced-player__menu-item-label">Velocidade</span>
                        <span class="advanced-player__menu-item-value">${this.state.playbackRate}x</span>
                    </li>
                    ${this.config.qualities.length > 0 ? `
                    <li class="advanced-player__menu-item" data-action="open-menu" data-target="quality">
                        <span class="advanced-player__menu-item-label">Qualidade</span>
                        <span class="advanced-player__menu-item-value">Auto</span>
                    </li>
                    ` : ''}
                    ${this.config.subtitles ? `
                    <li class="advanced-player__menu-item" data-action="open-menu" data-target="subtitles">
                        <span class="advanced-player__menu-item-label">Legendas</span>
                        <span class="advanced-player__menu-item-value">${this.state.subtitlesEnabled ? 'Ativadas' : 'Desativadas'}</span>
                    </li>
                    ` : ''}
                </ul>
            </div>

            <!-- Speed Menu -->
            <div class="advanced-player__menu-panel" data-menu="speed" style="display: none;">
                <div class="advanced-player__menu-header">
                    <button class="advanced-player__menu-back" data-action="back-menu">
                        ${this.icons.back}
                    </button>
                    <div class="advanced-player__menu-title">Velocidade de reprodução</div>
                </div>
                <ul class="advanced-player__menu-list">
                    ${[0.25, 0.5, 0.75, 1, 1.25, 1.5, 1.75, 2].map(speed => `
                        <li class="advanced-player__menu-item ${speed === this.state.playbackRate ? 'active' : ''}" 
                            data-action="set-speed" data-value="${speed}">
                            <span class="advanced-player__menu-item-label">${speed === 1 ? 'Normal' : speed + 'x'}</span>
                            ${this.icons.check}
                        </li>
                    `).join('')}
                </ul>
            </div>

            <!-- Quality Menu -->
            ${this.config.qualities.length > 0 ? `
            <div class="advanced-player__menu-panel" data-menu="quality" style="display: none;">
                <div class="advanced-player__menu-header">
                    <button class="advanced-player__menu-back" data-action="back-menu">
                        ${this.icons.back}
                    </button>
                    <div class="advanced-player__menu-title">Qualidade</div>
                </div>
                <ul class="advanced-player__menu-list">
                    <li class="advanced-player__menu-item active" data-action="set-quality" data-value="auto">
                        <span class="advanced-player__menu-item-label">Auto</span>
                        ${this.icons.check}
                    </li>
                    ${this.config.qualities.map(quality => `
                        <li class="advanced-player__menu-item" data-action="set-quality" data-value="${quality.label}">
                            <span class="advanced-player__menu-item-label">${quality.label}</span>
                            ${this.icons.check}
                        </li>
                    `).join('')}
                </ul>
            </div>
            ` : ''}

            <!-- Subtitles Menu -->
            ${this.config.subtitles ? `
            <div class="advanced-player__menu-panel" data-menu="subtitles" style="display: none;">
                <div class="advanced-player__menu-header">
                    <button class="advanced-player__menu-back" data-action="back-menu">
                        ${this.icons.back}
                    </button>
                    <div class="advanced-player__menu-title">Legendas</div>
                </div>
                <ul class="advanced-player__menu-list">
                    <li class="advanced-player__menu-item ${!this.state.subtitlesEnabled ? 'active' : ''}" 
                        data-action="toggle-subtitles" data-value="off">
                        <span class="advanced-player__menu-item-label">Desativadas</span>
                        ${this.icons.check}
                    </li>
                    <li class="advanced-player__menu-item ${this.state.subtitlesEnabled ? 'active' : ''}" 
                        data-action="toggle-subtitles" data-value="on">
                        <span class="advanced-player__menu-item-label">Português</span>
                        ${this.icons.check}
                    </li>
                    <li class="advanced-player__menu-item" data-action="open-menu" data-target="subtitle-size">
                        <span class="advanced-player__menu-item-label">Tamanho</span>
                        <span class="advanced-player__menu-item-value">${this.state.subtitleSize}</span>
                    </li>
                </ul>
            </div>

            <!-- Subtitle Size Menu -->
            <div class="advanced-player__menu-panel" data-menu="subtitle-size" style="display: none;">
                <div class="advanced-player__menu-header">
                    <button class="advanced-player__menu-back" data-action="back-menu">
                        ${this.icons.back}
                    </button>
                    <div class="advanced-player__menu-title">Tamanho das legendas</div>
                </div>
                <ul class="advanced-player__menu-list">
                    ${['small', 'medium', 'large'].map(size => `
                        <li class="advanced-player__menu-item ${size === this.state.subtitleSize ? 'active' : ''}" 
                            data-action="set-subtitle-size" data-value="${size}">
                            <span class="advanced-player__menu-item-label">${size === 'small' ? 'Pequeno' : size === 'medium' ? 'Médio' : 'Grande'}</span>
                            ${this.icons.check}
                        </li>
                    `).join('')}
                </ul>
            </div>
            ` : ''}
        `;
    }

    /**
     * Cache DOM elements
     */
    cacheElements() {
        this.video = this.container.querySelector('.advanced-player__video');
        this.playBtn = this.container.querySelector('.advanced-player__btn--play');
        this.centerPlayBtn = this.container.querySelector('.advanced-player__center-play');
        this.backwardBtn = this.container.querySelector('.advanced-player__btn--backward');
        this.forwardBtn = this.container.querySelector('.advanced-player__btn--forward');
        this.volumeBtn = this.container.querySelector('.advanced-player__btn--volume');
        this.volumeSlider = this.container.querySelector('.advanced-player__slider--volume');
        this.timelineCont = this.container.querySelector('.advanced-player__timeline-container');
        this.timeline = this.container.querySelector('.advanced-player__timeline');
        this.progress = this.container.querySelector('.advanced-player__progress');
        this.buffer = this.container.querySelector('.advanced-player__buffer');
        this.timeCurrent = this.container.querySelector('.advanced-player__time-current');
        this.timeDuration = this.container.querySelector('.advanced-player__time-duration');
        this.settingsBtn = this.container.querySelector('.advanced-player__btn--settings');
        this.settingsMenu = this.container.querySelector('.advanced-player__settings-menu');
        this.fullscreenBtn = this.container.querySelector('.advanced-player__btn--fullscreen');
        this.theaterBtn = this.container.querySelector('.advanced-player__btn--theater');
        this.pipBtn = this.container.querySelector('.advanced-player__btn--pip');
        this.themeBtn = this.container.querySelector('.advanced-player__btn--theme');
        this.subtitlesBtn = this.container.querySelector('.advanced-player__btn--subtitles');
        this.preview = this.container.querySelector('.advanced-player__timeline-preview');
        this.previewThumb = this.container.querySelector('.advanced-player__preview-thumbnail');
        this.previewTime = this.container.querySelector('.advanced-player__preview-time');
        this.gestureLeft = this.container.querySelector('.advanced-player__gesture-indicator.left');
        this.gestureRight = this.container.querySelector('.advanced-player__gesture-indicator.right');
    }

    /**
     * Setup video element
     */
    setupVideo() {
        if (this.config.src) {
            this.video.src = this.config.src;
        }
        this.video.volume = this.state.volume;
        this.video.muted = this.state.muted;

        // Enable aggressive preloading for better buffering
        this.video.preload = 'auto';
    }

    /**
     * Attach event listeners
     */
    attachEvents() {
        // Video events
        this.video.addEventListener('loadedmetadata', () => this.onLoadedMetadata());
        this.video.addEventListener('timeupdate', () => this.onTimeUpdate());
        this.video.addEventListener('progress', () => this.onProgress());
        this.video.addEventListener('waiting', () => this.onWaiting());
        this.video.addEventListener('canplay', () => this.onCanPlay());
        this.video.addEventListener('ended', () => this.onEnded());
        this.video.addEventListener('play', () => this.onPlay());
        this.video.addEventListener('pause', () => this.onPause());
        this.video.addEventListener('error', () => this.onError());
        this.video.addEventListener('stalled', () => this.onStalled());

        // Control events
        this.playBtn.addEventListener('click', () => this.togglePlay());
        this.centerPlayBtn.addEventListener('click', () => this.togglePlay());
        this.backwardBtn.addEventListener('click', () => this.skip(-10));
        this.forwardBtn.addEventListener('click', () => this.skip(10));
        this.volumeBtn.addEventListener('click', () => this.toggleMute());
        this.volumeSlider.addEventListener('input', (e) => this.setVolume(e.target.value / 100));
        this.fullscreenBtn.addEventListener('click', () => this.toggleFullscreen());
        this.theaterBtn.addEventListener('click', () => this.toggleTheater());
        this.pipBtn.addEventListener('click', () => this.togglePiP());
        this.themeBtn.addEventListener('click', () => this.toggleTheme());
        this.settingsBtn.addEventListener('click', () => this.toggleSettings());

        if (this.subtitlesBtn) {
            this.subtitlesBtn.addEventListener('click', () => this.toggleSubtitles());
        }

        // Timeline events
        this.timelineCont.addEventListener('click', (e) => this.seek(e));
        this.timelineCont.addEventListener('mousemove', (e) => this.showPreview(e));
        this.timelineCont.addEventListener('mouseleave', () => this.hidePreview());

        // Settings menu events
        this.settingsMenu.addEventListener('click', (e) => this.handleMenuClick(e));

        // Container events for auto-hide controls
        this.container.addEventListener('mousemove', () => this.showControls());
        this.container.addEventListener('mouseleave', () => this.hideControls());
        this.video.addEventListener('click', () => this.togglePlay());

        // Fullscreen change
        document.addEventListener('fullscreenchange', () => this.onFullscreenChange());
        document.addEventListener('webkitfullscreenchange', () => this.onFullscreenChange());
    }

    /**
     * Setup keyboard shortcuts
     */
    setupKeyboardShortcuts() {
        document.addEventListener('keydown', (e) => {
            // Only handle if player is focused or visible
            if (!this.isPlayerFocused()) return;

            switch (e.key.toLowerCase()) {
                case 'k':
                case ' ':
                    e.preventDefault();
                    this.togglePlay();
                    break;
                case 'j':
                    e.preventDefault();
                    this.skip(-10);
                    break;
                case 'l':
                    e.preventDefault();
                    this.skip(10);
                    break;
                case 'f':
                    e.preventDefault();
                    this.toggleFullscreen();
                    break;
                case 't':
                    e.preventDefault();
                    this.toggleTheater();
                    break;
                case 'm':
                    e.preventDefault();
                    this.toggleMute();
                    break;
                case 'i':
                    e.preventDefault();
                    this.togglePiP();
                    break;
                case 'c':
                    e.preventDefault();
                    if (this.config.subtitles) this.toggleSubtitles();
                    break;
                case 'arrowleft':
                    e.preventDefault();
                    this.skip(-5);
                    break;
                case 'arrowright':
                    e.preventDefault();
                    this.skip(5);
                    break;
                case 'arrowup':
                    e.preventDefault();
                    this.setVolume(Math.min(1, this.state.volume + 0.05));
                    break;
                case 'arrowdown':
                    e.preventDefault();
                    this.setVolume(Math.max(0, this.state.volume - 0.05));
                    break;
                default:
                    // Number keys 0-9 for seeking
                    if (e.key >= '0' && e.key <= '9') {
                        e.preventDefault();
                        const percent = parseInt(e.key) / 10;
                        this.video.currentTime = this.state.duration * percent;
                    }
            }
        });
    }

    /**
     * Setup mobile gesture detection
     */
    setupMobileGestures() {
        this.video.addEventListener('touchstart', (e) => {
            this.touchStartX = e.touches[0].clientX;
            this.touchStartY = e.touches[0].clientY;
            this.touchStartTime = Date.now();
        });

        this.video.addEventListener('touchend', (e) => {
            const touchEndX = e.changedTouches[0].clientX;
            const touchEndY = e.changedTouches[0].clientY;
            const touchEndTime = Date.now();

            const deltaX = touchEndX - this.touchStartX;
            const deltaY = touchEndY - this.touchStartY;
            const deltaTime = touchEndTime - this.touchStartTime;

            // Double tap detection
            if (deltaTime < 300 && Math.abs(deltaX) < 10 && Math.abs(deltaY) < 10) {
                const timeSinceLastTap = touchEndTime - this.lastTap;

                if (timeSinceLastTap < 300) {
                    // Double tap detected
                    const videoWidth = this.video.offsetWidth;
                    const tapX = touchEndX - this.video.getBoundingClientRect().left;

                    if (tapX < videoWidth / 3) {
                        // Left side - skip backward
                        this.skip(-10);
                        this.showGestureIndicator('left');
                    } else if (tapX > (videoWidth * 2) / 3) {
                        // Right side - skip forward
                        this.skip(10);
                        this.showGestureIndicator('right');
                    } else {
                        // Center - toggle play
                        this.togglePlay();
                    }
                }

                this.lastTap = touchEndTime;
            }
        });
    }

    /**
     * Video event handlers
     */
    onLoadedMetadata() {
        this.state.duration = this.video.duration;
        this.timeDuration.textContent = this.formatTime(this.state.duration);
        this.updateChapterMarkers();
    }

    onTimeUpdate() {
        this.state.currentTime = this.video.currentTime;
        this.timeCurrent.textContent = this.formatTime(this.state.currentTime);

        const percent = (this.state.currentTime / this.state.duration) * 100;
        this.progress.style.width = percent + '%';
    }

    onProgress() {
        if (this.video.buffered.length > 0) {
            const bufferedEnd = this.video.buffered.end(this.video.buffered.length - 1);
            const percent = (bufferedEnd / this.state.duration) * 100;
            this.buffer.style.width = percent + '%';
        }
    }

    onWaiting() {
        this.container.classList.add('loading');
    }

    onCanPlay() {
        this.container.classList.remove('loading');
    }

    onEnded() {
        this.state.playing = false;
        this.container.classList.add('paused');
        this.container.classList.remove('playing');
        this.updatePlayButton();

        if (this.config.onEnded && typeof this.config.onEnded === 'function') {
            this.config.onEnded();
        }
    }

    onPlay() {
        this.state.playing = true;
        this.container.classList.remove('paused');
        this.container.classList.add('playing');
        this.updatePlayButton();
        this.startControlsTimer();

        // Reset retry counter on successful playback
        this.retryCount = 0;
    }

    onPause() {
        this.state.playing = false;
        this.container.classList.add('paused');
        this.container.classList.remove('playing');
        this.updatePlayButton();
        this.showControls();
    }

    onError() {
        const error = this.video.error;
        if (!error) return;

        console.error('Video error:', error.code, error.message);

        // Save current position for recovery
        this.lastPlaybackPosition = this.video.currentTime;

        // Network errors are recoverable with retry
        if (error.code === MediaError.MEDIA_ERR_NETWORK || error.code === MediaError.MEDIA_ERR_SRC_NOT_SUPPORTED) {
            this.retryPlayback();
        } else {
            console.error('Non-recoverable video error:', error);
        }
    }

    onStalled() {
        console.warn('Video stalled, attempting recovery...');
        // Track stalled position
        this.lastPlaybackPosition = this.video.currentTime;

        // Try to recover by seeking slightly forward if buffering is stalled
        setTimeout(() => {
            if (this.video.readyState < 3) { // HAVE_FUTURE_DATA
                console.log('Attempting recovery from stalled state...');
                this.retryPlayback();
            }
        }, 2000);
    }

    retryPlayback() {
        if (this.retryCount >= this.maxRetries) {
            console.error('Max retries reached. Playback failed.');
            this.container.classList.add('error');
            return;
        }

        this.retryCount++;
        const delay = Math.min(1000 * Math.pow(2, this.retryCount - 1), 8000); // Exponential backoff, max 8s

        console.log(`Retry attempt ${this.retryCount}/${this.maxRetries} in ${delay}ms...`);

        clearTimeout(this.retryTimeout);
        this.retryTimeout = setTimeout(() => {
            console.log('Retrying video playback...');

            // Reload the video source
            const currentSrc = this.video.src;
            const currentTime = this.lastPlaybackPosition;
            const wasPlaying = this.state.playing;

            this.video.src = '';
            this.video.load();
            this.video.src = currentSrc;
            this.video.load();

            // Restore position and playing state
            this.video.addEventListener('loadedmetadata', () => {
                this.video.currentTime = currentTime;
                if (wasPlaying) {
                    this.play();
                }
            }, { once: true });

        }, delay);
    }

    onFullscreenChange() {
        const isFullscreen = !!(document.fullscreenElement || document.webkitFullscreenElement);
        this.state.fullscreen = isFullscreen;

        if (isFullscreen) {
            this.container.classList.add('fullscreen');
        } else {
            this.container.classList.remove('fullscreen');
        }

        this.updateFullscreenButton();
    }

    /**
     * Playback controls
     */
    togglePlay() {
        if (this.state.playing) {
            this.pause();
        } else {
            this.play();
        }
    }

    play() {
        const playPromise = this.video.play();
        if (playPromise !== undefined) {
            playPromise.catch(error => {
                console.error('Play failed:', error);
            });
        }
    }

    pause() {
        this.video.pause();
    }

    skip(seconds) {
        this.video.currentTime = Math.max(0, Math.min(this.state.duration, this.video.currentTime + seconds));
    }

    seek(e) {
        const rect = this.timeline.getBoundingClientRect();
        const percent = (e.clientX - rect.left) / rect.width;
        this.video.currentTime = percent * this.state.duration;
    }

    /**
     * Volume controls
     */
    toggleMute() {
        this.state.muted = !this.state.muted;
        this.video.muted = this.state.muted;
        this.updateVolumeButton();
    }

    setVolume(volume) {
        this.state.volume = Math.max(0, Math.min(1, volume));
        this.video.volume = this.state.volume;
        this.volumeSlider.value = this.state.volume * 100;
        this.saveVolume();
        this.updateVolumeButton();

        if (this.state.volume > 0) {
            this.state.muted = false;
            this.video.muted = false;
        }
    }

    /**
     * Settings controls
     */
    setPlaybackRate(rate) {
        this.state.playbackRate = rate;
        this.video.playbackRate = rate;
        this.updateSettingsMenu();
    }

    setQuality(quality) {
        // Implementation depends on backend support
        console.log('Quality changed to:', quality);
        this.state.quality = quality;
        this.updateSettingsMenu();
    }

    toggleSubtitles() {
        this.state.subtitlesEnabled = !this.state.subtitlesEnabled;

        const track = this.video.textTracks[0];
        if (track) {
            track.mode = this.state.subtitlesEnabled ? 'showing' : 'hidden';
        }

        this.updateSubtitlesButton();
        this.updateSettingsMenu();
    }

    setSubtitleSize(size) {
        this.state.subtitleSize = size;
        this.container.setAttribute('data-subtitle-size', size);
        this.updateSettingsMenu();
    }

    /**
     * View mode controls
     */
    toggleFullscreen() {
        if (!this.state.fullscreen) {
            if (this.container.requestFullscreen) {
                this.container.requestFullscreen();
            } else if (this.container.webkitRequestFullscreen) {
                this.container.webkitRequestFullscreen();
            }
        } else {
            if (document.exitFullscreen) {
                document.exitFullscreen();
            } else if (document.webkitExitFullscreen) {
                document.webkitExitFullscreen();
            }
        }
    }

    toggleTheater() {
        this.state.theaterMode = !this.state.theaterMode;
        this.container.classList.toggle('theater-mode');
        this.updateTheaterButton();
    }

    async togglePiP() {
        try {
            if (this.state.pip) {
                await document.exitPictureInPicture();
                this.state.pip = false;
            } else {
                await this.video.requestPictureInPicture();
                this.state.pip = true;
            }
        } catch (error) {
            console.error('PiP failed:', error);
        }
    }

    toggleTheme() {
        this.config.theme = this.config.theme === 'dark' ? 'light' : 'dark';
        this.applyTheme();
    }

    applyTheme() {
        this.container.setAttribute('data-theme', this.config.theme);
    }

    /**
     * Settings menu
     */
    toggleSettings() {
        this.state.settingsOpen = !this.state.settingsOpen;
        this.settingsMenu.classList.toggle('active');

        if (!this.state.settingsOpen) {
            this.showMainMenu();
        }
    }

    handleMenuClick(e) {
        const item = e.target.closest('.advanced-player__menu-item');
        const backBtn = e.target.closest('.advanced-player__menu-back');

        if (backBtn) {
            this.navigateMenuBack();
            return;
        }

        if (!item) return;

        const action = item.dataset.action;
        const value = item.dataset.value;
        const target = item.dataset.target;

        switch (action) {
            case 'open-menu':
                this.showMenu(target);
                break;
            case 'back-menu':
                this.navigateMenuBack();
                break;
            case 'set-speed':
                this.setPlaybackRate(parseFloat(value));
                this.toggleSettings();
                break;
            case 'set-quality':
                this.setQuality(value);
                this.toggleSettings();
                break;
            case 'toggle-subtitles':
                this.state.subtitlesEnabled = value === 'on';
                this.toggleSubtitles();
                break;
            case 'set-subtitle-size':
                this.setSubtitleSize(value);
                break;
        }
    }

    showMenu(menuName) {
        const panels = this.settingsMenu.querySelectorAll('.advanced-player__menu-panel');
        panels.forEach(panel => {
            panel.style.display = panel.dataset.menu === menuName ? 'block' : 'none';
        });
        this.state.currentMenu = menuName;
    }

    showMainMenu() {
        this.showMenu('main');
    }

    navigateMenuBack() {
        this.showMainMenu();
    }

    updateSettingsMenu() {
        // Update speed value
        const speedValue = this.settingsMenu.querySelector('[data-target="speed"] .advanced-player__menu-item-value');
        if (speedValue) {
            speedValue.textContent = this.state.playbackRate + 'x';
        }

        // Update active states
        this.settingsMenu.querySelectorAll('.advanced-player__menu-item').forEach(item => {
            item.classList.remove('active');
        });

        // Mark active speed
        const activeSpeed = this.settingsMenu.querySelector(`[data-action="set-speed"][data-value="${this.state.playbackRate}"]`);
        if (activeSpeed) activeSpeed.classList.add('active');

        // Mark active subtitle size
        const activeSize = this.settingsMenu.querySelector(`[data-action="set-subtitle-size"][data-value="${this.state.subtitleSize}"]`);
        if (activeSize) activeSize.classList.add('active');
    }

    /**
     * Timeline preview
     */
    showPreview(e) {
        const rect = this.timeline.getBoundingClientRect();
        const percent = (e.clientX - rect.left) / rect.width;
        const time = percent * this.state.duration;

        this.previewTime.textContent = this.formatTime(time);
        this.preview.style.left = e.clientX - rect.left + 'px';

        // TODO: Load thumbnail sprite for preview
        // this.previewThumb.src = this.getThumbnailForTime(time);
    }

    hidePreview() {
        // Preview hides via CSS
    }

    /**
     * Controls visibility
     */
    showControls() {
        this.container.classList.remove('controls-hidden');
        this.state.controlsVisible = true;

        if (this.state.playing) {
            this.startControlsTimer();
        }
    }

    hideControls() {
        if (this.state.playing && !this.state.settingsOpen) {
            this.container.classList.add('controls-hidden');
            this.state.controlsVisible = false;
        }
    }

    startControlsTimer() {
        clearTimeout(this.controlsTimer);
        this.controlsTimer = setTimeout(() => {
            this.hideControls();
        }, this.controlsDelay);
    }

    /**
     * Mobile gesture indicators
     */
    showGestureIndicator(side) {
        const indicator = side === 'left' ? this.gestureLeft : this.gestureRight;
        indicator.classList.add('active');

        setTimeout(() => {
            indicator.classList.remove('active');
        }, 400);
    }

    /**
     * UI updates
     */
    updatePlayButton() {
        const icon = this.state.playing ? this.icons.pause : this.icons.play;
        this.playBtn.innerHTML = icon + '<span class="advanced-player__tooltip">' +
            (this.state.playing ? 'Pausar (k)' : 'Reproduzir (k)') + '</span>';
    }

    updateVolumeButton() {
        let icon;
        if (this.state.muted || this.state.volume === 0) {
            icon = this.icons.volumeMuted;
        } else if (this.state.volume < 0.5) {
            icon = this.icons.volumeLow;
        } else {
            icon = this.icons.volumeHigh;
        }

        this.volumeBtn.innerHTML = icon + '<span class="advanced-player__tooltip">Mudo (m)</span>';
    }

    updateFullscreenButton() {
        const icon = this.state.fullscreen ? this.icons.fullscreenExit : this.icons.fullscreen;
        this.fullscreenBtn.innerHTML = icon + '<span class="advanced-player__tooltip">Tela cheia (f)</span>';
    }

    updateTheaterButton() {
        const icon = this.state.theaterMode ? this.icons.theaterExit : this.icons.theater;
        this.theaterBtn.innerHTML = icon + '<span class="advanced-player__tooltip">Modo teatro (t)</span>';
    }

    updateSubtitlesButton() {
        if (!this.subtitlesBtn) return;

        const icon = this.state.subtitlesEnabled ? this.icons.subtitlesOn : this.icons.subtitles;
        this.subtitlesBtn.innerHTML = icon + '<span class="advanced-player__tooltip">Legendas (c)</span>';
    }

    updateChapterMarkers() {
        if (!this.config.chapters || this.config.chapters.length === 0) return;

        const markersHTML = this.config.chapters.map(chapter => {
            const percent = (chapter.time / this.state.duration) * 100;
            return `<div class="advanced-player__chapter-marker" style="left: ${percent}%"></div>`;
        }).join('');

        this.timeline.insertAdjacentHTML('beforeend', markersHTML);
    }

    /**
     * Utility functions
     */
    formatTime(seconds) {
        if (isNaN(seconds)) return '0:00';

        const h = Math.floor(seconds / 3600);
        const m = Math.floor((seconds % 3600) / 60);
        const s = Math.floor(seconds % 60);

        if (h > 0) {
            return `${h}:${m.toString().padStart(2, '0')}:${s.toString().padStart(2, '0')}`;
        }
        return `${m}:${s.toString().padStart(2, '0')}`;
    }

    isPlayerFocused() {
        // Check if player is in viewport and not hidden
        const rect = this.container.getBoundingClientRect();
        return rect.top < window.innerHeight && rect.bottom > 0;
    }

    saveVolume() {
        localStorage.setItem('advanced-player-volume', this.state.volume);
    }

    loadVolume() {
        const saved = localStorage.getItem('advanced-player-volume');
        return saved ? parseFloat(saved) : 1;
    }

    /**
     * Public API
     */
    destroy() {
        // Clean up event listeners and DOM
        this.video.pause();
        this.container.innerHTML = '';
    }

    getCurrentTime() {
        return this.video.currentTime;
    }

    setCurrentTime(time) {
        this.video.currentTime = time;
    }

    getDuration() {
        return this.video.duration;
    }

    /**
     * SVG Icons
     */
    get icons() {
        return {
            play: '<svg viewBox="0 0 24 24"><path d="M8 5v14l11-7z"/></svg>',
            pause: '<svg viewBox="0 0 24 24"><path d="M6 4h4v16H6V4zm8 0h4v16h-4V4z"/></svg>',
            replay: '<svg viewBox="0 0 24 24"><path d="M12 5V1L7 6l5 5V7c3.31 0 6 2.69 6 6s-2.69 6-6 6-6-2.69-6-6H4c0 4.42 3.58 8 8 8s8-3.58 8-8-3.58-8-8-8z"/><text x="9" y="16" font-size="8" fill="currentColor">10</text></svg>',
            forward: '<svg viewBox="0 0 24 24"><path d="M12 5V1l5 5-5 5V7c-3.31 0-6 2.69-6 6s2.69 6 6 6 6-2.69 6-6h2c0 4.42-3.58 8-8 8s-8-3.58-8-8 3.58-8 8-8z"/><text x="9" y="16" font-size="8" fill="currentColor">10</text></svg>',
            volumeHigh: '<svg viewBox="0 0 24 24"><path d="M3 9v6h4l5 5V4L7 9H3zm13.5 3c0-1.77-1.02-3.29-2.5-4.03v8.05c1.48-.73 2.5-2.25 2.5-4.02zM14 3.23v2.06c2.89.86 5 3.54 5 6.71s-2.11 5.85-5 6.71v2.06c4.01-.91 7-4.49 7-8.77s-2.99-7.86-7-8.77z"/></svg>',
            volumeLow: '<svg viewBox="0 0 24 24"><path d="M7 9v6h4l5 5V4l-5 5H7z"/></svg>',
            volumeMuted: '<svg viewBox="0 0 24 24"><path d="M16.5 12c0-1.77-1.02-3.29-2.5-4.03v2.21l2.45 2.45c.03-.2.05-.41.05-.63zm2.5 0c0 .94-.2 1.82-.54 2.64l1.51 1.51C20.63 14.91 21 13.5 21 12c0-4.28-2.99-7.86-7-8.77v2.06c2.89.86 5 3.54 5 6.71zM4.27 3L3 4.27 7.73 9H3v6h4l5 5v-6.73l4.25 4.25c-.67.52-1.42.93-2.25 1.18v2.06c1.38-.31 2.63-.95 3.69-1.81L19.73 21 21 19.73l-9-9L4.27 3zM12 4L9.91 6.09 12 8.18V4z"/></svg>',
            settings: '<svg viewBox="0 0 24 24"><path d="M19.14 12.94c.04-.3.06-.61.06-.94 0-.32-.02-.64-.07-.94l2.03-1.58c.18-.14.23-.41.12-.61l-1.92-3.32c-.12-.22-.37-.29-.59-.22l-2.39.96c-.5-.38-1.03-.7-1.62-.94l-.36-2.54c-.04-.24-.24-.41-.48-.41h-3.84c-.24 0-.43.17-.47.41l-.36 2.54c-.59.24-1.13.57-1.62.94l-2.39-.96c-.22-.08-.47 0-.59.22L2.74 8.87c-.12.21-.08.47.12.61l2.03 1.58c-.05.3-.09.63-.09.94s.02.64.07.94l-2.03 1.58c-.18.14-.23.41-.12.61l1.92 3.32c.12.22.37.29.59.22l2.39-.96c.5.38 1.03.7 1.62.94l.36 2.54c.05.24.24.41.48.41h3.84c.24 0 .44-.17.47-.41l.36-2.54c.59-.24 1.13-.56 1.62-.94l2.39.96c.22.08.47 0 .59-.22l1.92-3.32c.12-.22.07-.47-.12-.61l-2.01-1.58zM12 15.6c-1.98 0-3.6-1.62-3.6-3.6s1.62-3.6 3.6-3.6 3.6 1.62 3.6 3.6-1.62 3.6-3.6 3.6z"/></svg>',
            fullscreen: '<svg viewBox="0 0 24 24"><path d="M7 14H5v5h5v-2H7v-3zm-2-4h2V7h3V5H5v5zm12 7h-3v2h5v-5h-2v3zM14 5v2h3v3h2V5h-5z"/></svg>',
            fullscreenExit: '<svg viewBox="0 0 24 24"><path d="M5 16h3v3h2v-5H5v2zm3-8H5v2h5V5H8v3zm6 11h2v-3h3v-2h-5v5zm2-11V5h-2v5h5V8h-3z"/></svg>',
            theater: '<svg viewBox="0 0 24 24"><path d="M19 7H5c-1.1 0-2 .9-2 2v6c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2V9c0-1.1-.9-2-2-2zm0 8H5V9h14v6z"/></svg>',
            theaterExit: '<svg viewBox="0 0 24 24"><path d="M19 6H5c-1.1 0-2 .9-2 2v8c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2V8c0-1.1-.9-2-2-2zm0 10H5V8h14v8z"/></svg>',
            pip: '<svg viewBox="0 0 24 24"><path d="M19 7h-8v6h8V7zm2-4H3c-1.1 0-2 .9-2 2v14c0 1.1.9 1.98 2 1.98h18c1.1 0 2-.88 2-1.98V5c0-1.1-.9-2-2-2zm0 16.01H3V4.98h18v14.03z"/></svg>',
            subtitles: '<svg viewBox="0 0 24 24"><path d="M20 4H4c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h16c1.1 0 2-.9 2-2V6c0-1.1-.9-2-2-2zM4 12h4v2H4v-2zm10 6H4v-2h10v2zm6 0h-4v-2h4v2zm0-4H10v-2h10v2z"/></svg>',
            subtitlesOn: '<svg viewBox="0 0 24 24"><path d="M20 4H4c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h16c1.1 0 2-.9 2-2V6c0-1.1-.9-2-2-2zM4 12h4v2H4v-2zm10 6H4v-2h10v2zm6 0h-4v-2h4v2zm0-4H10v-2h10v2z" fill="currentColor"/></svg>',
            theme: '<svg viewBox="0 0 24 24"><path d="M12 3c-4.97 0-9 4.03-9 9s4.03 9 9 9c.83 0 1.5-.67 1.5-1.5 0-.39-.15-.74-.39-1.01-.23-.26-.38-.61-.38-.99 0-.83.67-1.5 1.5-1.5H16c2.76 0 5-2.24 5-5 0-4.42-4.03-8-9-8zm-5.5 9c-.83 0-1.5-.67-1.5-1.5S5.67 9 6.5 9 8 9.67 8 10.5 7.33 12 6.5 12zm3-4C8.67 8 8 7.33 8 6.5S8.67 5 9.5 5s1.5.67 1.5 1.5S10.33 8 9.5 8zm5 0c-.83 0-1.5-.67-1.5-1.5S13.67 5 14.5 5s1.5.67 1.5 1.5S15.33 8 14.5 8zm3 4c-.83 0-1.5-.67-1.5-1.5S16.67 9 17.5 9s1.5.67 1.5 1.5-.67 1.5-1.5 1.5z"/></svg>',
            check: '<svg class="advanced-player__menu-item-check" viewBox="0 0 24 24"><path d="M9 16.17L4.83 12l-1.42 1.41L9 19 21 7l-1.41-1.41z" fill="currentColor"/></svg>',
            back: '<svg viewBox="0 0 24 24"><path d="M20 11H7.83l5.59-5.59L12 4l-8 8 8 8 1.41-1.41L7.83 13H20v-2z" fill="currentColor"/></svg>'
        };
    }
}

// Export for use
if (typeof module !== 'undefined' && module.exports) {
    module.exports = AdvancedVideoPlayer;
}
