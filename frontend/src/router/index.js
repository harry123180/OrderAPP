import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    redirect: '/pos/login'
  },

  // Auth routes
  {
    path: '/pos/login',
    name: 'Login',
    component: () => import('../views/pos/Login.vue')
  },

  // Admin routes
  {
    path: '/admin',
    component: () => import('../views/admin/AdminLayout.vue'),
    children: [
      {
        path: '',
        redirect: '/admin/dashboard'
      },
      {
        path: 'dashboard',
        name: 'AdminDashboard',
        component: () => import('../views/admin/Dashboard.vue')
      },
      {
        path: 'employees',
        name: 'EmployeeManage',
        component: () => import('../views/admin/EmployeeManage.vue')
      },
      {
        path: 'tables',
        name: 'TableManage',
        component: () => import('../views/admin/TableManage.vue')
      },
      {
        path: 'menu',
        name: 'MenuManage',
        component: () => import('../views/admin/MenuManage.vue')
      },
      {
        path: 'qrcode',
        name: 'QRCodeManage',
        component: () => import('../views/admin/QRCodeManage.vue')
      },
      {
        path: 'reports/daily',
        name: 'DailyReport',
        component: () => import('../views/admin/DailyReport.vue')
      },
      {
        path: 'reports/monthly',
        name: 'MonthlyReport',
        component: () => import('../views/admin/MonthlyReport.vue')
      },
      {
        path: 'schedule',
        name: 'Schedule',
        component: () => import('../views/admin/Schedule.vue')
      },
      {
        path: 'salary',
        name: 'Salary',
        component: () => import('../views/admin/Salary.vue')
      }
    ]
  },

  // POS routes
  {
    path: '/pos',
    component: () => import('../views/pos/PosLayout.vue'),
    children: [
      {
        path: '',
        redirect: '/pos/dashboard'
      },
      {
        path: 'dashboard',
        name: 'PosDashboard',
        component: () => import('../views/pos/Dashboard.vue')
      },
      {
        path: 'checkout/:tableId',
        name: 'Checkout',
        component: () => import('../views/pos/Checkout.vue'),
        props: true
      }
    ]
  },

  // Customer routes
  {
    path: '/customer',
    component: () => import('../views/customer/CustomerLayout.vue'),
    children: [
      {
        path: 'menu',
        name: 'CustomerMenu',
        component: () => import('../views/customer/Menu.vue')
      },
      {
        path: 'cart',
        name: 'Cart',
        component: () => import('../views/customer/Cart.vue')
      },
      {
        path: 'confirm/:orderId',
        name: 'OrderConfirm',
        component: () => import('../views/customer/OrderConfirm.vue'),
        props: true
      }
    ]
  },

  // Employee routes
  {
    path: '/employee',
    component: () => import('../views/employee/EmployeeLayout.vue'),
    children: [
      {
        path: 'hours',
        name: 'MyHours',
        component: () => import('../views/employee/MyHours.vue')
      },
      {
        path: 'schedule',
        name: 'MySchedule',
        component: () => import('../views/employee/MySchedule.vue')
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
