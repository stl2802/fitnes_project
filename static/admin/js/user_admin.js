(function($) {
    'use strict';
    
    $(document).ready(function() {
        // Функция для показа/скрытия полей тренера
        function toggleTrainerFields() {
            var roleValue = $('#id_role').val();
            var trainerFieldset = $('fieldset.trainer-fields');
            
            if (roleValue === 'trainer') {
                // Показываем поля тренера
                trainerFieldset.show();
                
                // Делаем поля обязательными
                $('#id_specialization').prop('required', true);
                $('#id_work_experience').prop('required', true);
                $('#id_trainer_rating').prop('required', false); // Рейтинг не обязателен
                $('#id_is_available').prop('required', false);
                
                // Добавляем подсказки
                $('#id_specialization').siblings('.help').text('Это поле обязательно для тренера');
                $('#id_work_experience').siblings('.help').text('Это поле обязательно для тренера');
            } else {
                // Скрываем поля тренера
                trainerFieldset.hide();
                
                // Убираем обязательность
                $('#id_specialization').prop('required', false);
                $('#id_work_experience').prop('required', false);
                $('#id_trainer_rating').prop('required', false);
                $('#id_is_available').prop('required', false);
                
                // Очищаем подсказки
                $('#id_specialization').siblings('.help').text('');
                $('#id_work_experience').siblings('.help').text('');
            }
        }
        
        // Инициализация при загрузке страницы
        toggleTrainerFields();
        
        // Отслеживаем изменения в поле role
        $('#id_role').change(toggleTrainerFields);
        
        // Также обрабатываем изменения при сабмите формы (на всякий случай)
        $('form').on('submit', function() {
            var roleValue = $('#id_role').val();
            
            if (roleValue !== 'trainer') {
                // Если не тренер, очищаем обязательность полей тренера
                $('#id_specialization').prop('required', false);
                $('#id_work_experience').prop('required', false);
            }
        });
    });
})(django.jQuery);