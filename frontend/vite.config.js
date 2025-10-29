import { sveltekit } from '@sveltejs/kit/vite';
import { defineConfig } from 'vite';

export default defineConfig({
	plugins: [sveltekit()],
	server: {
		hmr: {
			overlay: false
		}
	},
	define: {
		global: 'globalThis',
		'process.env': '{}',
		'process.browser': 'true',
		'process.version': '""'
	},
	optimizeDeps: {
		include: ['ethers']
	},
	resolve: {
		alias: {
			global: 'globalThis'
		}
	},
	build: {
		rollupOptions: {
			external: []
		}
	}
});
