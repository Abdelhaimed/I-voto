<script>
	import '../app.css';
	import { onMount } from 'svelte';
	import { auth } from '$lib/auth';
	import Header from '$lib/components/Header.svelte';
	import LoadingSpinner from '$lib/components/LoadingSpinner.svelte';

	onMount(() => {
		auth.init();
	});
</script>

<svelte:head>
	<title>ZK-Voto - Secure Voting System</title>
	<meta name="description" content="A secure voting system with zero-knowledge proofs" />
</svelte:head>

<div class="app">
	<Header />
	
	<main class="main">
		<slot />
	</main>
	
	<footer class="footer">
		<div class="container">
			<p>&copy; 2024 ZK-Voto. Secure voting with zero-knowledge proofs.</p>
		</div>
	</footer>
</div>
