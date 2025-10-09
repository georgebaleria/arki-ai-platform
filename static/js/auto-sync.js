/**
 * Auto-Sync JavaScript - Real-time page updates when database changes
 */

class AutoSync {
    constructor() {
        this.checkInterval = 30000; // Check every 30 seconds
        this.lastUpdateTime = null;
        this.isEnabled = true;
        this.updateCallbacks = [];
        
        // Initialize auto-sync
        this.init();
    }
    
    init() {
        console.log('Auto-sync initialized');
        
        // Start periodic checks
        this.startPeriodicCheck();
        
        // Add page visibility change listener
        document.addEventListener('visibilitychange', () => {
            if (document.hidden) {
                this.pause();
            } else {
                this.resume();
            }
        });
        
        // Add beforeunload listener to stop monitoring
        window.addEventListener('beforeunload', () => {
            this.stop();
        });
    }
    
    startPeriodicCheck() {
        if (this.checkIntervalId) {
            clearInterval(this.checkIntervalId);
        }
        
        this.checkIntervalId = setInterval(() => {
            if (this.isEnabled) {
                this.checkForUpdates();
            }
        }, this.checkInterval);
    }
    
    async checkForUpdates() {
        try {
            const response = await fetch('/api/check-updates');
            const data = await response.json();
            
            if (data.updated && data.update_time !== this.lastUpdateTime) {
                console.log('Database updates detected:', data);
                this.lastUpdateTime = data.update_time;
                
                // Trigger update callbacks
                this.triggerUpdateCallbacks(data);
                
                // Show update notification
                this.showUpdateNotification(data);
                
                // Reload page content
                await this.reloadPageContent();
            }
        } catch (error) {
            console.error('Error checking for updates:', error);
        }
    }
    
    triggerUpdateCallbacks(data) {
        this.updateCallbacks.forEach(callback => {
            try {
                callback(data);
            } catch (error) {
                console.error('Error in update callback:', error);
            }
        });
    }
    
    showUpdateNotification(data) {
        // Create notification element
        const notification = document.createElement('div');
        notification.className = 'auto-sync-notification';
        notification.innerHTML = `
            <div class="notification-content">
                <i class="fas fa-sync-alt"></i>
                <span>Database updated! ${data.laws_count} laws available.</span>
                <button onclick="this.parentElement.parentElement.remove()" class="btn-close">×</button>
            </div>
        `;
        
        // Add styles
        notification.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            background: linear-gradient(135deg, var(--primary-teal), var(--primary-blue));
            color: white;
            padding: 12px 16px;
            border-radius: 8px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.15);
            z-index: 1000;
            animation: slideIn 0.3s ease-out;
        `;
        
        // Add to page
        document.body.appendChild(notification);
        
        // Auto-remove after 5 seconds
        setTimeout(() => {
            if (notification.parentElement) {
                notification.remove();
            }
        }, 5000);
    }
    
    async reloadPageContent() {
        const currentPage = window.location.pathname;
        
        if (currentPage === '/' || currentPage === '/index') {
            await this.reloadHomePage();
        } else if (currentPage === '/laws') {
            await this.reloadLawsPage();
        } else if (currentPage === '/quiz') {
            await this.reloadQuizPage();
        }
    }
    
    async reloadHomePage() {
        try {
            const response = await fetch('/api/law-summary');
            const summary = await response.json();
            
            // Update law count
            const lawCountElement = document.querySelector('[data-law-count]');
            if (lawCountElement) {
                lawCountElement.textContent = `${summary.total_laws}+ Philippine architecture and construction laws`;
            }
            
            // Update categories
            this.updateHomePageCategories(summary.categories);
            
        } catch (error) {
            console.error('Error reloading home page:', error);
        }
    }
    
    updateHomePageCategories(categories) {
        const categoryCards = document.querySelectorAll('.law-card');
        let cardIndex = 0;
        
        Object.entries(categories).forEach(([category, data]) => {
            if (cardIndex < categoryCards.length) {
                const card = categoryCards[cardIndex];
                const titleElement = card.querySelector('h6');
                const contentElement = card.querySelector('p');
                
                if (titleElement && contentElement) {
                    titleElement.textContent = category;
                    contentElement.textContent = data.laws.slice(0, 5).join(', ');
                }
                
                cardIndex++;
            }
        });
    }
    
    async reloadLawsPage() {
        try {
            // Reload the entire laws section
            const response = await fetch('/laws');
            const html = await response.text();
            
            // Parse the response and extract laws grid
            const parser = new DOMParser();
            const doc = parser.parseFromString(html, 'text/html');
            const newLawsGrid = doc.querySelector('#lawsGrid');
            
            if (newLawsGrid) {
                const currentLawsGrid = document.querySelector('#lawsGrid');
                if (currentLawsGrid) {
                    currentLawsGrid.innerHTML = newLawsGrid.innerHTML;
                }
            }
            
            // Update categories filter
            await this.updateLawsCategories();
            
        } catch (error) {
            console.error('Error reloading laws page:', error);
        }
    }
    
    async updateLawsCategories() {
        try {
            const response = await fetch('/api/law-categories');
            const categories = await response.json();
            
            const categoryFilter = document.getElementById('categoryFilter');
            if (categoryFilter) {
                // Clear existing options except "All Categories"
                const allOption = categoryFilter.querySelector('option[value=""]');
                categoryFilter.innerHTML = '';
                if (allOption) {
                    categoryFilter.appendChild(allOption);
                }
                
                // Add new categories
                categories.forEach(category => {
                    const option = document.createElement('option');
                    option.value = category;
                    option.textContent = category;
                    categoryFilter.appendChild(option);
                });
            }
        } catch (error) {
            console.error('Error updating law categories:', error);
        }
    }
    
    async reloadQuizPage() {
        try {
            await this.updateLawsCategories();
            
            // Update quiz topic options
            const response = await fetch('/api/law-categories');
            const categories = await response.json();
            
            const quizTopicSelect = document.getElementById('quizTopic');
            if (quizTopicSelect) {
                // Clear existing options except "All Topics"
                const allOption = quizTopicSelect.querySelector('option[value=""]');
                quizTopicSelect.innerHTML = '';
                if (allOption) {
                    quizTopicSelect.appendChild(allOption);
                }
                
                // Add new categories
                categories.forEach(category => {
                    const option = document.createElement('option');
                    option.value = category;
                    option.textContent = category;
                    quizTopicSelect.appendChild(option);
                });
            }
        } catch (error) {
            console.error('Error reloading quiz page:', error);
        }
    }
    
    onUpdate(callback) {
        this.updateCallbacks.push(callback);
    }
    
    pause() {
        this.isEnabled = false;
        console.log('Auto-sync paused');
    }
    
    resume() {
        this.isEnabled = true;
        console.log('Auto-sync resumed');
        // Check immediately when resuming
        this.checkForUpdates();
    }
    
    stop() {
        this.isEnabled = false;
        if (this.checkIntervalId) {
            clearInterval(this.checkIntervalId);
        }
        console.log('Auto-sync stopped');
    }
    
    forceUpdate() {
        fetch('/api/force-update')
            .then(response => response.json())
            .then(data => {
                console.log('Force update triggered:', data);
            })
            .catch(error => {
                console.error('Error forcing update:', error);
            });
    }
}

// Initialize auto-sync when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.autoSync = new AutoSync();
    
    // Add CSS for notifications
    const style = document.createElement('style');
    style.textContent = `
        @keyframes slideIn {
            from { transform: translateX(100%); opacity: 0; }
            to { transform: translateX(0); opacity: 1; }
        }
        
        .notification-content {
            display: flex;
            align-items: center;
            gap: 8px;
        }
        
        .notification-content .btn-close {
            background: none;
            border: none;
            color: white;
            font-size: 18px;
            cursor: pointer;
            margin-left: auto;
        }
    `;
    document.head.appendChild(style);
});

// Export for global access
window.AutoSync = AutoSync;
