<template>
  <div class="page about-page">
    <h2 class="page-title page-title-accent">О нас</h2>

    <div class="about-block card">
      <p>
        Мы — команда разработчиков, создающая сервис, который объединяет
        онлайн-кинотеатр и быструю доставку закусок в единую экосистему домашнего отдыха.
        Наш проект рождается из простой идеи: человек, решивший провести вечер дома с фильмом,
        не должен тратить часы на поиск контента, заказ еды и организацию досуга по отдельности.
        Мы соединяем каталог кино, трейлеры, отзывы, корзину билетов и доставку снеков так,
        чтобы путь от выбора фильма до уютного просмотра занимал минуты, а не полвечера.
        Экономия времени — наш главный подарок тем, кто ценит домашние развлечения.
      </p>
    </div>

    <div class="roadmap card">
      <h3>Будущие нововведения</h3>
      <ul>
        <li>
          <span class="roadmap-tag">Скоро</span>
          <strong>Мини-игры</strong> — интерактивные викторины и челленджи во время просмотра, дающие бонусы к покупке
        </li>
        <li>
          <span class="roadmap-tag">План</span>
          <strong>Интеграция с такси</strong> — ссылки на внешние сервисы для поездок в кинотеатры по скидке
        </li>
        <li>
          <span class="roadmap-tag">План</span>
          <strong>Билеты в кинотеатрах</strong> — покупка реальных сеансов по скидке через партнёрские сети
        </li>
      </ul>
    </div>
  </div>
</template>

<style scoped>
.about-page {
  max-width: 800px;
}

.page-title-accent::after {
  content: '';
  display: block;
  width: 60px;
  height: 3px;
  background: #e50914;
  margin-top: 8px;
}

.about-block p {
  font-size: 17px;
  line-height: 1.75;
  color: #d0d0d0;
}

.about-block strong {
  color: #e50914;
}

.roadmap {
  margin-top: 28px;
}

.roadmap h3 {
  color: #fff;
  font-size: 18px;
  margin-bottom: 16px;
  text-transform: uppercase;
  letter-spacing: 0.08em;
}

.roadmap ul {
  list-style: none;
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.roadmap li {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  padding: 12px;
  background: rgba(229, 9, 20, 0.05);
  border-left: 3px solid #e50914;
  border-radius: 0 8px 8px 0;
}

.roadmap-tag {
  font-size: 10px;
  text-transform: uppercase;
  letter-spacing: 0.1em;
  background: #2a2a2a;
  color: #e50914;
  padding: 4px 8px;
  border-radius: 4px;
  flex-shrink: 0;
}

.roadmap strong {
  color: #fff;
}
</style>
