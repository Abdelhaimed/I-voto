<script>
	let message = 'Welcome to ZK-Voto!';
</script>

<div class="container">
	<div class="hero">
		<h1>ZK-Voto</h1>
		<p class="hero-subtitle">Secure Voting System with Zero-Knowledge Proofs</p>
		<p class="hero-description">
			Cast your vote securely and transparently using blockchain technology and zero-knowledge proofs.
		</p>
		
		<div class="hero-actions">
			<a href="/login" class="btn btn-primary btn-lg">Connect Wallet</a>
			<a href="/elections" class="btn btn-outline btn-lg">View Elections</a>
		</div>
	</div>
	
	<div class="features">
		<div class="feature-grid">
			<div class="feature-card">
				<h3>🔐 Secure</h3>
				<p>Your vote is encrypted and protected using advanced cryptography</p>
			</div>
			<div class="feature-card">
				<h3>🔍 Transparent</h3>
				<p>All votes are recorded on the blockchain for public verification</p>
			</div>
			<div class="feature-card">
				<h3>⚡ Fast</h3>
				<p>Cast your vote quickly and see results in real-time</p>
			</div>
		</div>
	</div>
</div>

<style>
	.hero {
		text-align: center;
		padding: 4rem 0;
		max-width: 800px;
		margin: 0 auto;
	}
	
	.hero h1 {
		font-size: 3rem;
		font-weight: bold;
		color: var(--primary-color);
		margin-bottom: 1rem;
	}
	
	.hero-subtitle {
		font-size: 1.5rem;
		color: var(--text-secondary);
		margin-bottom: 1rem;
	}
	
	.hero-description {
		font-size: 1.125rem;
		color: var(--text-secondary);
		margin-bottom: 2rem;
		line-height: 1.6;
	}
	
	.hero-actions {
		display: flex;
		gap: 1rem;
		justify-content: center;
		flex-wrap: wrap;
	}
	
	.features {
		padding: 4rem 0;
		background: var(--surface);
		margin-top: 4rem;
	}
	
	.feature-grid {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
		gap: 2rem;
		max-width: 1000px;
		margin: 0 auto;
	}
	
	.feature-card {
		background: white;
		padding: 2rem;
		border-radius: 1rem;
		box-shadow: var(--shadow);
		text-align: center;
	}
	
	.feature-card h3 {
		font-size: 1.5rem;
		margin-bottom: 1rem;
		color: var(--text-primary);
	}
	
	.feature-card p {
		color: var(--text-secondary);
		line-height: 1.6;
	}
	
	@media (max-width: 640px) {
		.hero h1 {
			font-size: 2rem;
		}
		
		.hero-subtitle {
			font-size: 1.25rem;
		}
		
		.hero-actions {
			flex-direction: column;
			align-items: center;
		}
		
		.hero-actions .btn {
			width: 100%;
			max-width: 300px;
		}
	}
</style>