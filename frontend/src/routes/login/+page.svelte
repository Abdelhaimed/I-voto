<script>
	let message = 'Login Page Working!';
</script>

<div class="container">
	<div class="login-container">
		<div class="login-card">
			<div class="login-header">
				<h1>Connect Your Wallet</h1>
				<p>Sign in with MetaMask to access the voting system</p>
			</div>

			<div class="login-actions">
				<button class="btn btn-primary btn-lg">
					Connect MetaMask
				</button>
				
				<p class="login-help">
					Make sure you have MetaMask installed and are connected to the correct network.
				</p>
			</div>
		</div>
	</div>
</div>

<style>
	.login-container {
		display: flex;
		justify-content: center;
		align-items: center;
		min-height: 60vh;
		padding: 2rem 0;
	}
	
	.login-card {
		background: white;
		border: 1px solid var(--border);
		border-radius: 1rem;
		padding: 3rem;
		box-shadow: 0 10px 25px 0 rgb(0 0 0 / 0.1);
		text-align: center;
		max-width: 500px;
		width: 100%;
	}
	
	.login-header h1 {
		font-size: 2rem;
		font-weight: bold;
		margin-bottom: 0.5rem;
		color: var(--text-primary);
	}
	
	.login-header p {
		color: var(--text-secondary);
		margin-bottom: 2rem;
	}
	
	.login-actions {
		display: flex;
		flex-direction: column;
		align-items: center;
		gap: 1rem;
	}
	
	.btn-lg {
		padding: 1rem 2rem;
		font-size: 1.125rem;
		min-width: 200px;
	}
	
	.login-help {
		font-size: 0.875rem;
		color: var(--text-secondary);
		max-width: 300px;
	}
</style>