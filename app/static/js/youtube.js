/**
 * YouTube Integration JavaScript
 * Handles YouTube-specific functionality
 */

// Helper function to format numbers
function formatYouTubeNumber(num) {
    if (num >= 1000000) {
        return (num / 1000000).toFixed(1) + 'M';
    } else if (num >= 1000) {
        return (num / 1000).toFixed(1) + 'K';
    }
    return num.toString();
}

// Helper function to escape HTML
function escapeYouTubeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// YouTube player utilities
const YouTubePlayer = {
    instances: new Map(),

    create(elementId, videoId, options = {}) {
        const instance = new YT.Player(elementId, {
            videoId: videoId,
            playerVars: {
                autoplay: options.autoplay || 0,
                modestbranding: 1,
                rel: 0,
                ...options.playerVars
            },
            events: options.events || {}
        });

        this.instances.set(elementId, instance);
        return instance;
    },

    destroy(elementId) {
        const instance = this.instances.get(elementId);
        if (instance) {
            instance.destroy();
            this.instances.delete(elementId);
        }
    }
};

// Export for use in other scripts
if (typeof module !== 'undefined' && module.exports) {
    module.exports = { YouTubePlayer, formatYouTubeNumber, escapeYouTubeHtml };
}
