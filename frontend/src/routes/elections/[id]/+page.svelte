<script lang="ts">
	import { onMount } from 'svelte';
	import { page } from '$app/stores';
	import { auth } from '$lib/auth';
	import { api, type Election, type Candidate } from '$lib/api';
	import LoadingSpinner from '$lib/components/LoadingSpinner.svelte';
	import VotingInterface from '$lib/components/VotingInterface.svelte';
	import ElectionResults from '$lib/components/ElectionResults.svelte';
	import { goto } from '$app/navigation';

	let election: Election | null = null;
	let candidates: Candidate[] = [];
	let loading = true;
	let error = '';
	let eligibility: any = null;
	let electionStatus: any = null;

	$: electionId = parseInt($page.params.id);

	onMount(async () => {
		if (!$auth.isAuthenticated) {
			goto('/login');
			return;
		}
		await loadElectionData();
	});

	async function loadElectionData() {
		loading = true;
		error = '';

		try {
			// Load election details
			const electionResponse = await api.getElection(electionId);
			if (!electionResponse.data) {
				error = electionResponse.error || 'Election not found';
				loading = false;
				return;
			}
			election = electionResponse.data;

			// Load candidates
			const candidatesResponse = await api.getCandidates(electionId);
			if (candidatesResponse.data) {
				candidates = candidatesResponse.data;
			}

			// Check eligibility
			const eligibilityResponse = await api.checkEligibility(electionId);
			if (eligibilityResponse.data) {
				eligibility = eligibilityResponse.data;
			}

			// Get election status
			const statusResponse = await api.getElectionStatus(electionId);
			if (statusResponse.data) {
				electionStatus = statusResponse.data;
			}
		} catch (err) {
			error = 'Failed to load election data';
		} finally {
			loading = false;
		}
	}

	function formatDate(dateString: string | undefined): string {
		if (!dateString) return 'TBD';
		return new Date(dateString).toLocaleString();
	}
</script>

<svelte:head>
	<title>{election?.title || 'Election'} - ZK-Voto</title>
</svelte:head>

{#if loading}
	<div class="container">
		<LoadingSpinner text="Loading election..." />
	</div>
{:else if error}
	<div class="container">
		<div class="error-state">
			<h2>Error</h2>
			<p>{error}</p>
			<button class="btn btn-primary" on:click={loadElectionData}>Retry</button>
		</div>
	</div>
{:else if election}
	<div class="container">
		<div class="election-details">
			<div class="election-header">
				<h1>{election.title}</h1>
				{#if electionStatus}
					<span class="status {electionStatus.is_finished ? 'status-success' : 'status-pending'}">
						{electionStatus.is_finished ? 'Completed' : 'Active'}
					</span>
				{/if}
			</div>

			{#if election.description}
				<div class="election-description">
					<p>{election.description}</p>
				</div>
			{/if}

			<div class="election-info">
				<div class="info-grid">
					<div class="info-item">
						<strong>Start Time:</strong>
						<span>{formatDate(election.start_time)}</span>
					</div>
					<div class="info-item">
						<strong>End Time:</strong>
						<span>{formatDate(election.end_time)}</span>
					</div>
					{#if eligibility}
						<div class="info-item">
							<strong>Your Status:</strong>
							<span class="status {eligibility.eligible ? 'status-success' : 'status-error'}">
								{eligibility.eligible ? 'Eligible' : 'Not Eligible'}
							</span>
						</div>
						{#if eligibility.has_voted}
							<div class="info-item">
								<strong>Vote Status:</strong>
								<span class="status status-success">Voted</span>
							</div>
						{/if}
					{/if}
				</div>
			</div>

			{#if eligibility?.eligible && !eligibility.has_voted && !electionStatus?.is_finished}
				<VotingInterface {election} {candidates} onVoteSuccess={loadElectionData} />
			{:else if electionStatus?.is_finished}
				<ElectionResults {election} />
			{:else if eligibility?.has_voted}
				<div class="voted-message">
					<h3>Thank you for voting!</h3>
					<p>Your vote has been recorded. Results will be available after the election ends.</p>
					<ElectionResults {election} />
				</div>
			{:else}
				<div class="not-eligible">
					<h3>Not Eligible</h3>
					<p>You are not eligible to vote in this election.</p>
					{#if eligibility?.message}
						<p class="error-text">{eligibility.message}</p>
					{/if}
				</div>
			{/if}
		</div>
	</div>
{/if}

<style>
	.election-details {
		max-width: 800px;
		margin: 0 auto;
	}
	
	.election-header {
		display: flex;
		justify-content: space-between;
		align-items: flex-start;
		margin-bottom: 2rem;
		padding-bottom: 1rem;
		border-bottom: 2px solid var(--border);
	}
	
	.election-header h1 {
		font-size: 2.5rem;
		font-weight: bold;
		margin: 0;
		color: var(--text-primary);
		flex: 1;
		margin-right: 1rem;
	}
	
	.election-description {
		margin-bottom: 2rem;
		padding: 1.5rem;
		background: var(--surface);
		border-radius: 0.5rem;
		border-left: 4px solid var(--primary-color);
	}
	
	.election-description p {
		margin: 0;
		line-height: 1.6;
		color: var(--text-primary);
	}
	
	.election-info {
		margin-bottom: 2rem;
	}
	
	.info-grid {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
		gap: 1rem;
	}
	
	.info-item {
		display: flex;
		justify-content: space-between;
		align-items: center;
		padding: 1rem;
		background: var(--surface);
		border-radius: 0.5rem;
		border: 1px solid var(--border);
	}
	
	.info-item strong {
		color: var(--text-primary);
	}
	
	.info-item span {
		color: var(--text-secondary);
	}
	
	.voted-message {
		text-align: center;
		padding: 2rem;
		background: var(--surface);
		border-radius: 0.5rem;
		border: 1px solid var(--border);
		margin-bottom: 2rem;
	}
	
	.voted-message h3 {
		color: var(--success-color);
		margin-bottom: 1rem;
	}
	
	.not-eligible {
		text-align: center;
		padding: 2rem;
		background: var(--surface);
		border-radius: 0.5rem;
		border: 1px solid var(--border);
	}
	
	.not-eligible h3 {
		color: var(--error-color);
		margin-bottom: 1rem;
	}
	
	.error-text {
		color: var(--error-color);
		font-size: 0.875rem;
		margin-top: 0.5rem;
	}
	
	.error-state {
		text-align: center;
		padding: 3rem;
	}
	
	.error-state h2 {
		color: var(--error-color);
		margin-bottom: 1rem;
	}
	
	@media (max-width: 640px) {
		.election-header {
			flex-direction: column;
			align-items: flex-start;
			gap: 1rem;
		}
		
		.election-header h1 {
			font-size: 2rem;
			margin-right: 0;
		}
		
		.info-grid {
			grid-template-columns: 1fr;
		}
		
		.info-item {
			flex-direction: column;
			align-items: flex-start;
			gap: 0.5rem;
		}
	}
</style>
