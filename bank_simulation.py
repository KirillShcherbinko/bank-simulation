import simpy
import random
import time


def set_time(env_now: float) -> str:
    """Возвращает текущее симулированное время в формате HH:MM.SS."""
    sec = env_now + time.time()
    return time.strftime('%H:%M.%S', time.localtime(sec))


def service_process(env, name: str, queue: simpy.Resource, service_mean: float, service_type: str):
    """Процесс обслуживания клиента в очереди (у кассира или банкомата)."""
    with queue.request() as request:
        yield request
        print(f'{name} started {service_type} service at {set_time(env.now)}')
        service_time = random.expovariate(1.0 / service_mean)
        yield env.timeout(service_time)
        print(f'{name} finished {service_type} service at {set_time(env.now)}')


def customer(env, name: str, teller_queue: simpy.Resource, atm_queue: simpy.Resource):
    """Процесс клиента, который может выбрать обслуживание у кассира или банкомата."""
    print(f'{name} arrived at {set_time(env.now)}')

    if random.choice([True, False]):
        yield from service_process(env, name, teller_queue, 300.0, 'teller')
    else:
        yield from service_process(env, name, atm_queue, 180.0, 'ATM')

        if random.choice([True, False]):
            yield from service_process(env, name, teller_queue, 300.0, 'teller after ATM')

    print(f'{name} left the bank at {set_time(env.now)}')


def setup(env, num_tellers: int, num_atms: int, arrival_rate: float):
    """Создаёт и запускает клиентов с экспоненциальным временем прибытия."""
    teller_queue = simpy.Resource(env, num_tellers)
    atm_queue = simpy.Resource(env, num_atms)

    i = 0
    while True:
        yield env.timeout(random.expovariate(arrival_rate))
        i += 1
        env.process(customer(env, f'Customer {i}', teller_queue, atm_queue))


def run_simulation(simulation_t=1200, num_tellers=2, num_atms=2, arrival_rate=1 / 120):
    """Запускает имитацию банка."""
    env = simpy.Environment()
    env.process(setup(env, num_tellers, num_atms, arrival_rate))
    env.run(until=simulation_t)
    return env.now


def main():
    """Главная функция для демонстрации работы симуляции."""
    print("🏦 Bank Simulation started...\n")

    simulation_time = 3000  # время симуляции в секундах
    num_tellers = 2  # число консультантов
    num_atms = 2  # число ATM
    arrival_rate = 1 / 120  # частота прибытия

    end_time = run_simulation(simulation_t=simulation_time,
                              num_tellers=num_tellers,
                              num_atms=num_atms,
                              arrival_rate=arrival_rate)

    print(f"\n✅ Simulation finished at virtual time {end_time}")


if __name__ == "__main__":
    main()
