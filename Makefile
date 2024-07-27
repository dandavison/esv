worker-scene:
	time python examples/temporal/worker_scene.py

worker-scene-profile:
	time python -m cProfile -o prof.out examples/temporal/worker_scene.py
