// Centralized routing system for ZK-Voto
class AuthRouter {
  constructor() {
    this.routes = {
      'super_admin': 'admin.html',
      'org_admin': 'admin.html', 
      'candidate': 'candidate.html',
      'voter': 'index.html'
    };
    
    this.defaultRoute = 'index.html';
  }

  // Get user data from localStorage
  getCurrentUser() {
    try {
      const userData = localStorage.getItem('adminUser');
      return userData ? JSON.parse(userData) : null;
    } catch (error) {
      console.error('Error parsing user data:', error);
      return null;
    }
  }

  // Get user type from current user data
  getUserType() {
    const user = this.getCurrentUser();
    return user ? user.user_type : null;
  }

  // Check if user has specific role
  hasRole(role) {
    const user = this.getCurrentUser();
    if (!user || !user.roles) return false;
    return user.roles.includes(role);
  }

  // Get the appropriate route for current user
  getRouteForUser() {
    const userType = this.getUserType();
    const user = this.getCurrentUser();
    
    console.log('🔍 Routing Debug:', {
      userType: userType,
      user: user,
      roles: user ? user.roles : 'null',
      availableRoutes: this.routes
    });
    
    if (!userType) {
      console.log('No user type found, redirecting to default');
      return this.defaultRoute;
    }

    const route = this.routes[userType];
    if (!route) {
      console.log(`Unknown user type: ${userType}, redirecting to default`);
      return this.defaultRoute;
    }

    console.log(`User type: ${userType}, redirecting to: ${route}`);
    return route;
  }

  // Redirect user to appropriate page based on their role
  redirectUser() {
    const route = this.getRouteForUser();
    console.log(`Redirecting to: ${route}`);
    window.location.href = route;
  }

  // Check if user should be on current page
  isOnCorrectPage() {
    const currentPage = window.location.pathname.split('/').pop();
    const correctPage = this.getRouteForUser();
    
    return currentPage === correctPage;
  }

  // Check if user has permission for current page
  hasPermissionForCurrentPage() {
    const currentPage = window.location.pathname.split('/').pop();
    
    // Define page permissions
    const pagePermissions = {
      'admin.html': ['super_admin', 'org_admin'],
      'candidate.html': ['candidate', 'super_admin', 'org_admin'],
      'index.html': ['voter', 'candidate', 'super_admin', 'org_admin'],
      'login.html': [] // Everyone can access login
    };

    const requiredRoles = pagePermissions[currentPage] || [];
    
    // If no specific roles required, allow access
    if (requiredRoles.length === 0) return true;
    
    // Check if user has any of the required roles
    return requiredRoles.some(role => this.hasRole(role));
  }

  // Redirect if user is on wrong page
  redirectIfNeeded() {
    if (!this.isOnCorrectPage()) {
      console.log('User is on wrong page, redirecting...');
      this.redirectUser();
    }
  }

  // Redirect if user doesn't have permission for current page
  redirectIfNoPermission() {
    if (!this.hasPermissionForCurrentPage()) {
      console.log('User does not have permission for this page, redirecting...');
      this.redirectUser();
    }
  }

  // Initialize routing (call this on page load)
  init() {
    const user = this.getCurrentUser();
    
    if (!user) {
      console.log('No user data found, redirecting to login');
      window.location.href = 'login.html';
      return;
    }

    // Check if user has permission for current page
    this.redirectIfNoPermission();
    
    // Check if user should be redirected to their default page
    this.redirectIfNeeded();
  }

  // Get user display info
  getUserDisplayInfo() {
    const user = this.getCurrentUser();
    if (!user) return null;

    return {
      id: user.id,
      email: user.email,
      userType: user.user_type,
      roles: user.roles || [],
      displayName: user.email ? user.email.split('@')[0] : 'User',
      roleDisplay: user.user_type ? user.user_type.replace('_', ' ').toUpperCase() : 'User'
    };
  }
}

// Create global instance
window.authRouter = new AuthRouter();

// Auto-initialize on page load
document.addEventListener('DOMContentLoaded', function() {
  window.authRouter.init();
});
