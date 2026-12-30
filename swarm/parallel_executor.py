#!/usr/bin/env python3
"""
"""
import asyncio
import time
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any, Callable
import uuid

class TaskStatus(Enum):
    """Status of parallel tasks"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class TaskPriority(Enum):
    """Priority levels for tasks"""
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4

@dataclass
class ParallelTask:
    """A task that can be executed in parallel"""
    id: str
    name: str
    func: Callable
    args: Tuple = field(default_factory=tuple)
    kwargs: Dict = field(default_factory=dict)
    priority: TaskPriority = TaskPriority.MEDIUM
    dependencies: List[str] = field(default_factory=list)
    timeout_seconds: Optional[int] = None
    retry_count: int = 0
    max_retries: int = 3
    
    # Runtime state
    status: TaskStatus = TaskStatus.PENDING
    result: Any = None
    error: Optional[Exception] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    execution_time: float = 0.0

@dataclass
class ExecutionResult:
    """Result of parallel execution"""
    task_id: str
    status: TaskStatus
    result: Any = None
    error: Optional[Exception] = None
    execution_time: float = 0.0
    worker_id: Optional[str] = None

class ParallelExecutor:
    """
    
    Features:
    - Parallel execution of independent tasks
    - Dependency management and ordering
    - Worker pool management
    - Error recovery and retry logic
    - Resource monitoring and optimization
    - Conflict resolution for shared resources
    """
    
    def __init__(self, max_workers: int = 4, workspace_path: Optional[Path] = None):
        self.max_workers = max_workers
        self.workspace_path = workspace_path or Path.cwd()
        
        # Task management
        self.tasks: Dict[str, ParallelTask] = {}
        self.task_queue: asyncio.Queue = asyncio.Queue()
        self.running_tasks: Dict[str, asyncio.Task] = {}
        self.completed_tasks: Dict[str, ExecutionResult] = {}
        
        # Worker management
        self.workers: List[str] = [f"worker_{i}" for i in range(max_workers)]
        self.worker_tasks: Dict[str, str] = {}  # worker_id -> task_id
        
        # Execution state
        self.execution_semaphore = asyncio.Semaphore(max_workers)
        self.is_running = False
        self.execution_stats = {
            'total_tasks': 0,
            'completed_tasks': 0,
            'failed_tasks': 0,
            'total_execution_time': 0.0,
            'average_execution_time': 0.0
        }
        
        # Resource locks for conflict prevention
        self.resource_locks: Dict[str, asyncio.Lock] = {}
        
        # Performance tracking
        self.performance_metrics: List[Dict] = []

    def add_task(self, 
                name: str, 
                func: Callable, 
                args: Tuple = (), 
                kwargs: Dict = None,
                priority: TaskPriority = TaskPriority.MEDIUM,
                dependencies: List[str] = None,
                timeout_seconds: Optional[int] = None,
                max_retries: int = 3) -> str:
        """
        Add a task to the execution queue
        
        Args:
            name: Human-readable task name
            func: Function to execute
            args: Function arguments
            kwargs: Function keyword arguments
            priority: Task priority
            dependencies: List of task IDs this task depends on
            timeout_seconds: Task timeout in seconds
            max_retries: Maximum retry attempts
            
        Returns:
            Task ID
        """
        task_id = str(uuid.uuid4())
        
        task = ParallelTask(
            id=task_id,
            name=name,
            func=func,
            args=args,
            kwargs=kwargs or {},
            priority=priority,
            dependencies=dependencies or [],
            timeout_seconds=timeout_seconds,
            max_retries=max_retries
        )
        
        self.tasks[task_id] = task
        self.execution_stats['total_tasks'] += 1
        
        return task_id

    def add_resource_lock(self, resource_name: str):
        """Add a resource lock to prevent conflicts"""
        if resource_name not in self.resource_locks:
            self.resource_locks[resource_name] = asyncio.Lock()

    async def execute_task(self, task: ParallelTask, worker_id: str) -> ExecutionResult:
        """Execute a single task"""
        start_time = time.time()
        task.started_at = datetime.now()
        task.status = TaskStatus.RUNNING
        self.worker_tasks[worker_id] = task.id
        
        try:
            # Check dependencies
            for dep_id in task.dependencies:
                if dep_id not in self.completed_tasks:
                    raise Exception(f"Dependency {dep_id} not completed")
                if self.completed_tasks[dep_id].status != TaskStatus.COMPLETED:
                    raise Exception(f"Dependency {dep_id} failed")
            
            # Execute with timeout
            if task.timeout_seconds:
                result = await asyncio.wait_for(
                    task.func(*task.args, **task.kwargs),
                    timeout=task.timeout_seconds
                )
            else:
                if asyncio.iscoroutinefunction(task.func):
                    result = await task.func(*task.args, **task.kwargs)
                else:
                    result = task.func(*task.args, **task.kwargs)
            
            execution_time = time.time() - start_time
            
            return ExecutionResult(
                task_id=task.id,
                status=TaskStatus.COMPLETED,
                result=result,
                execution_time=execution_time,
                worker_id=worker_id
            )
            
        except asyncio.TimeoutError:
            error = Exception(f"Task {task.name} timed out after {task.timeout_seconds} seconds")
            return ExecutionResult(
                task_id=task.id,
                status=TaskStatus.FAILED,
                error=error,
                execution_time=time.time() - start_time,
                worker_id=worker_id
            )
            
        except Exception as e:
            return ExecutionResult(
                task_id=task.id,
                status=TaskStatus.FAILED,
                error=e,
                execution_time=time.time() - start_time,
                worker_id=worker_id
            )
            
        finally:
            task.completed_at = datetime.now()
            task.execution_time = time.time() - start_time
            if worker_id in self.worker_tasks:
                del self.worker_tasks[worker_id]

    async def worker_loop(self, worker_id: str):
        """Main worker loop for processing tasks"""
        while self.is_running or not self.task_queue.empty():
            try:
                # Get task from queue
                task = await asyncio.wait_for(self.task_queue.get(), timeout=1.0)
                
                # Execute task
                result = await self.execute_task(task, worker_id)
                
                # Store result
                self.completed_tasks[task.id] = result
                
                # Update stats
                if result.status == TaskStatus.COMPLETED:
                    self.execution_stats['completed_tasks'] += 1
                else:
                    self.execution_stats['failed_tasks'] += 1
                
                self.execution_stats['total_execution_time'] += result.execution_time
                self.execution_stats['average_execution_time'] = (
                    self.execution_stats['total_execution_time'] / 
                    max(1, len(self.completed_tasks))
                )
                
                # Track performance
                self.performance_metrics.append({
                    'task_id': task.id,
                    'task_name': task.name,
                    'worker_id': worker_id,
                    'execution_time': result.execution_time,
                    'status': result.status.value,
                    'timestamp': datetime.now().isoformat()
                })
                
                # Handle retries for failed tasks
                if result.status == TaskStatus.FAILED and task.retry_count < task.max_retries:
                    task.retry_count += 1
                    task.status = TaskStatus.PENDING
                    await self.task_queue.put(task)
                    print(f"  Retrying task {task.name} (attempt {task.retry_count}/{task.max_retries})")
                
            except asyncio.TimeoutError:
                # No task available, continue
                continue
            except Exception as e:
                print(f"Worker {worker_id} error: {e}")

    async def start_execution(self):
        """Start parallel execution of all tasks"""
        if self.is_running:
            return
        
        self.is_running = True
        
        # Sort tasks by priority and add to queue
        pending_tasks = [
            task for task in self.tasks.values() 
            if task.status == TaskStatus.PENDING
        ]
        
        # Sort by priority (higher first)
        pending_tasks.sort(key=lambda t: t.priority.value, reverse=True)
        
        # Add tasks to queue
        for task in pending_tasks:
            await self.task_queue.put(task)
        
        # Start worker tasks
        worker_tasks = []
        for worker_id in self.workers:
            task = asyncio.create_task(self.worker_loop(worker_id))
            worker_tasks.append(task)
        
        # Wait for all tasks to complete
        await self.task_queue.join()
        
        # Stop workers
        self.is_running = False
        await asyncio.gather(*worker_tasks, return_exceptions=True)

    def get_execution_summary(self) -> Dict[str, Any]:
        """Get summary of execution results"""
        completed = [r for r in self.completed_tasks.values() if r.status == TaskStatus.COMPLETED]
        failed = [r for r in self.completed_tasks.values() if r.status == TaskStatus.FAILED]
        
        # Calculate worker efficiency
        worker_stats = {}
        for worker_id in self.workers:
            worker_tasks = [r for r in self.completed_tasks.values() if r.worker_id == worker_id]
            if worker_tasks:
                avg_time = sum(r.execution_time for r in worker_tasks) / len(worker_tasks)
                worker_stats[worker_id] = {
                    'tasks_completed': len(worker_tasks),
                    'average_time': avg_time,
                    'success_rate': len([r for r in worker_tasks if r.status == TaskStatus.COMPLETED]) / len(worker_tasks)
                }
        
        return {
            'total_tasks': len(self.tasks),
            'completed_tasks': len(completed),
            'failed_tasks': len(failed),
            'success_rate': len(completed) / max(1, len(self.completed_tasks)) * 100,
            'total_execution_time': sum(r.execution_time for r in self.completed_tasks.values()),
            'average_execution_time': sum(r.execution_time for r in self.completed_tasks.values()) / max(1, len(self.completed_tasks)),
            'worker_stats': worker_stats,
            'performance_metrics': self.performance_metrics[-10:]  # Last 10 tasks
        }

    async def execute_swarm_agents_parallel(self, swarm_orchestrator) -> Dict[str, Any]:
        """
        Execute swarm agents in parallel where possible
        
        This is a specialized method for the swarm orchestrator that
        identifies which agents can run in parallel based on dependencies.
        """
        
        # Define agent execution functions
        async def run_observer():
            print("  Observer: Scanning for opportunities...")
            opportunities = await swarm_orchestrator.observer.scan_for_opportunities(hours=24)
            return {'opportunities': opportunities, 'agent': 'observer'}
        
        async def run_analyst(opportunities):
            print("  Analyst: Analyzing opportunities...")
            analyses = []
            for opp in opportunities[:3]:  # Limit to prevent overload
                analysis = await swarm_orchestrator.analyst.analyze_opportunity(opp)
                analyses.append(analysis)
            return {'analyses': analyses, 'agent': 'analyst'}
        
        async def run_proposer(analyses):
            print("  Proposer: Generating improvements...")
            proposals = []
            for analysis in analyses[:2]:  # Limit to prevent overload
                proposal = await swarm_orchestrator.proposer.generate_improvement(
                    problem_description=analysis.get('description', 'Unknown issue'),
                    priority='medium'
                )
                if proposal:
                    proposals.append(proposal)
            return {'proposals': proposals, 'agent': 'proposer'}
        
        async def run_validator(proposals):
            print("  Validator: Testing proposals...")
            validations = []
            for proposal in proposals:
                validation = await swarm_orchestrator.validator.test_proposal(proposal)
                validations.append(validation)
            return {'validations': validations, 'agent': 'validator'}
        
        async def run_executor(validations):
            print("  Executor: Implementing safe proposals...")
            implementations = []
            for validation in validations:
                if validation.get('safe', False):
                    # Get the corresponding proposal
                    proposal_id = validation.get('proposal_id')
                    if proposal_id:
                        implementation = await swarm_orchestrator.executor.execute_proposal({'id': proposal_id})
                        implementations.append(implementation)
            return {'implementations': implementations, 'agent': 'executor'}
        
        async def run_librarian(results):
            print("  Librarian: Documenting results...")
            for result in results:
                await swarm_orchestrator.librarian.store_knowledge(result)
            return {'documented': True, 'agent': 'librarian'}
        
        # Add tasks with dependencies
        observer_task = self.add_task("Observer Scan", run_observer, priority=TaskPriority.HIGH)
        
        # Analyst depends on Observer
        analyst_task = self.add_task(
            "Analyst Review", 
            run_analyst, 
            args=(None,),  # Will be filled with observer results
            priority=TaskPriority.HIGH,
            dependencies=[observer_task]
        )
        
        # Proposer depends on Analyst
        proposer_task = self.add_task(
            "Proposer Generate", 
            run_proposer,
            args=(None,),  # Will be filled with analyst results
            priority=TaskPriority.MEDIUM,
            dependencies=[analyst_task]
        )
        
        # Validator depends on Proposer
        validator_task = self.add_task(
            "Validator Test", 
            run_validator,
            args=(None,),  # Will be filled with proposer results
            priority=TaskPriority.MEDIUM,
            dependencies=[proposer_task]
        )
        
        # Executor depends on Validator
        executor_task = self.add_task(
            "Executor Implement", 
            run_executor,
            args=(None,),  # Will be filled with validator results
            priority=TaskPriority.LOW,
            dependencies=[validator_task]
        )
        
        # Librarian depends on Executor (can run in parallel with final stages)
        librarian_task = self.add_task(
            "Librarian Document", 
            run_librarian,
            args=(None,),  # Will be filled with all results
            priority=TaskPriority.LOW,
            dependencies=[executor_task]
        )
        
        # Update tasks with proper data flow
        def wire_task_data():
            """Wire up task data dependencies"""
            observer = self.tasks[observer_task]
            analyst = self.tasks[analyst_task]
            proposer = self.tasks[proposer_task]
            validator = self.tasks[validator_task]
            executor = self.tasks[executor_task]
            librarian = self.tasks[librarian_task]
            
            # Update analyst args to use observer results
            if observer_task in self.completed_tasks:
                observer_result = self.completed_tasks[observer_task].result
                analyst.args = (observer_result['opportunities'],)
            
            # Update proposer args to use analyst results
            if analyst_task in self.completed_tasks:
                analyst_result = self.completed_tasks[analyst_task].result
                proposer.args = (analyst_result['analyses'],)
            
            # Update validator args to use proposer results
            if proposer_task in self.completed_tasks:
                proposer_result = self.completed_tasks[proposer_task].result
                validator.args = (proposer_result['proposals'],)
            
            # Update executor args to use validator results
            if validator_task in self.completed_tasks:
                validator_result = self.completed_tasks[validator_task].result
                executor.args = (validator_result['validations'],)
            
            # Update librarian args to use all results
            if executor_task in self.completed_tasks:
                all_results = [
                    self.completed_tasks[tid].result 
                    for tid in [observer_task, analyst_task, proposer_task, validator_task, executor_task]
                    if tid in self.completed_tasks
                ]
                librarian.args = (all_results,)
        
        # Monkey patch the execute_task method to wire data
        original_execute = self.execute_task
        async def wired_execute_task(task, worker_id):
            wire_task_data()
            return await original_execute(task, worker_id)
        
        self.execute_task = wired_execute_task
        
        # Start execution
        await self.start_execution()
        
        # Return results
        return {
            'execution_summary': self.get_execution_summary(),
            'results': {
                task_id: result.result 
                for task_id, result in self.completed_tasks.items()
            }
        }


# Convenience function for testing
async def test_parallel_executor():
    """Test the parallel executor"""
    executor = ParallelExecutor(max_workers=3)
    
    print(" Testing Parallel Executor")
    print("=" * 50)
    
    # Add some test tasks
    async def task1():
        await asyncio.sleep(1)
        return "Task 1 completed"
    
    async def task2():
        await asyncio.sleep(2)
        return "Task 2 completed"
    
    def task3():
        time.sleep(1.5)
        return "Task 3 completed"
    
    # Add tasks
    task1_id = executor.add_task("Fast Task", task1, priority=TaskPriority.HIGH)
    task2_id = executor.add_task("Slow Task", task2, priority=TaskPriority.MEDIUM)
    task3_id = executor.add_task("Sync Task", task3, priority=TaskPriority.LOW)
    
    # Execute
    start_time = time.time()
    await executor.start_execution()
    execution_time = time.time() - start_time
    
    # Results
    summary = executor.get_execution_summary()
    
    print(f"\nExecution completed in {execution_time:.2f} seconds")
    print(f"Tasks completed: {summary['completed_tasks']}/{summary['total_tasks']}")
    print(f"Success rate: {summary['success_rate']:.1f}%")
    print(f"Average execution time: {summary['average_execution_time']:.2f}s")
    
    print("\nWorker performance:")
    for worker_id, stats in summary['worker_stats'].items():
        print(f"  {worker_id}: {stats['tasks_completed']} tasks, {stats['average_time']:.2f}s avg")
    
    print("\n Parallel Executor Test Complete!")


if __name__ == "__main__":
    asyncio.run(test_parallel_executor())
