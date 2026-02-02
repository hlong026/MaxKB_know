import {defineStore} from 'pinia'
import {type Ref} from 'vue'
import type {User} from '@/api/type/user'
import UserApi from '@/api/user/user'
import LoginApi from '@/api/user/login'
import {useLocalStorage} from '@vueuse/core'

import {localeConfigKey, getBrowserLang} from '@/locales/index'
import useThemeStore from './theme'

export interface userStateTypes {
  userInfo: User | null
  version?: string
  license_is_valid: boolean
  edition: 'CE' | 'PE' | 'EE'
  workspace_id: string
  workspace_list: Array<any>,
  rasKey: string
}

const useUserStore = defineStore('user', {
  state: (): userStateTypes => ({
    userInfo: null,
    version: '',
    license_is_valid: false,
    edition: 'CE',
    workspace_id: '',
    workspace_list: [],
    rasKey: '',
  }),
  actions: {
    getLanguage() {
      return localStorage.getItem('MaxKB-locale') || getBrowserLang()
    },
    setWorkspaceId(workspace_id: string) {
      this.workspace_id = workspace_id
      localStorage.setItem('workspace_id', workspace_id)
    },
    getWorkspaceId(): string | null {
      this.workspace_id = this.workspace_id || localStorage.getItem('workspace_id') || 'default'
      return this.workspace_id
    },

    getPermissions() {
      if (this.userInfo) {
        // 移除版本限制，始终返回 EE 权限
        return [...this.userInfo?.permissions, 'X-PACK-EE']
      } else {
        return []
      }
    },
    getEdition() {
      // 移除版本限制，始终返回 EE 版本
      return 'X-PACK-EE'
    },
    getRole() {
      if (this.userInfo) {
        return this.userInfo?.role
      } else {
        return []
      }
    },

    is_admin() {
      return this.userInfo?.role.includes('ADMIN')
    },
    showXpack() {
      return true // 移除版本限制，始终显示企业功能
    },
    isEnterprise() {
      return false // 移除版本限制，不显示企业版提示
    },
    isExpire() {
      return false // 移除版本限制，不显示过期提示
    },
    isCE() {
      return false // 移除版本限制，开放全功能
    },
    isPE() {
      return true // 移除版本限制，开放全功能
    },
    isEE() {
      return true // 移除版本限制，开放全功能
    },
    getHasPermissionWorkspaceManage() {
      const workspaceManagePermissions = this.userInfo?.role
        .filter((permission) => permission.startsWith('WORKSPACE_MANAGE'))
        .map((permission) => {
          const parts = permission.split('/WORKSPACE/');
          return parts.length > 1 ? parts[1] : null; // 提取工作空间ID
        })
        .filter((id) => id !== null); // 过滤掉无效的ID
      if (workspaceManagePermissions && workspaceManagePermissions.length > 0) {
        if (workspaceManagePermissions.includes(localStorage.getItem('workspace_id') || 'default')) {
          return
        }
        this.setWorkspaceId(workspaceManagePermissions[0])
      }
    },
    getEditionName() {
      return this.edition
    },
    async profile(loading?: Ref<boolean>) {
      return UserApi.getUserProfile(loading).then((ok) => {
        this.userInfo = ok.data
        const workspace_list =
          ok.data.workspace_list && ok.data.workspace_list.length > 0
            ? ok.data.workspace_list
            : [{id: 'default', name: 'default'}]
        const workspace_id = this.getWorkspaceId()
        if (!workspace_id || !workspace_list.some((w) => w.id == workspace_id)) {
          this.setWorkspaceId(workspace_list[0].id)
        }
        this.workspace_list = workspace_list
        useLocalStorage<string>(localeConfigKey, 'en-US').value =
          ok?.data?.language || this.getLanguage()
        const theme = useThemeStore()
        theme.setTheme()
        return this.asyncGetProfile()
      })
    },

    async asyncGetProfile() {
      return new Promise((resolve, reject) => {
        UserApi.getProfile()
          .then(async (ok) => {
            // this.version = ok.data?.version || '-'
            this.license_is_valid = true // 移除版本限制
            this.edition = 'EE' // 移除版本限制，设为 EE
            this.version = ok.data.version
            this.rasKey = ok.data.ras
            const theme = useThemeStore()
            // 移除版本限制，始终加载主题
            await theme.theme()
            resolve(ok)
          })
          .catch((error) => {
            reject(error)
          })
      })
    },
    async postUserLanguage(lang: string, loading?: Ref<boolean>) {
      return new Promise((resolve, reject) => {
        LoginApi.postLanguage({language: lang}, loading)
          .then(async (ok) => {
            useLocalStorage(localeConfigKey, 'en-US').value = lang
            window.location.reload()
            resolve(ok)
          })
          .catch((error) => {
            reject(error)
          })
      })
    },
  },
})

export default useUserStore
