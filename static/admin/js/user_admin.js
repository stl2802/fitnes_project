document.addEventListener('DOMContentLoaded', function() {
    // Функция для показа/скрытия полей тренера
    function toggleTrainerFields() {
        var isTrainerCheckbox = document.getElementById('id_is_trainer');
        var trainerFieldset = document.querySelector('fieldset.trainer-fields');
        
        if (!isTrainerCheckbox || !trainerFieldset) return;
        
        if (isTrainerCheckbox.checked) {
            // Показываем поля тренера
            trainerFieldset.style.display = 'block';
            
            // Делаем поля обязательными
            var specialization = document.getElementById('id_specialization');
            var workExperience = document.getElementById('id_work_experience');
            
            if (specialization) {
                specialization.required = true;
                // Добавляем звездочку к label
                var specializationLabel = specialization.closest('.form-row').querySelector('label');
                if (specializationLabel && !specializationLabel.innerHTML.includes('*')) {
                    specializationLabel.innerHTML += ' <span style="color:red">*</span>';
                }
            }
            
            if (workExperience) {
                workExperience.required = true;
                var workExperienceLabel = workExperience.closest('.form-row').querySelector('label');
                if (workExperienceLabel && !workExperienceLabel.innerHTML.includes('*')) {
                    workExperienceLabel.innerHTML += ' <span style="color:red">*</span>';
                }
            }
        } else {
            // Скрываем поля тренера
            trainerFieldset.style.display = 'none';
            
            // Убираем обязательность
            var specialization = document.getElementById('id_specialization');
            var workExperience = document.getElementById('id_work_experience');
            
            if (specialization) {
                specialization.required = false;
            }
            if (workExperience) {
                workExperience.required = false;
            }
        }
    }
    
    // Инициализация при загрузке страницы
    setTimeout(function() {
        toggleTrainerFields();
        
        // Слушаем изменения в чекбоксе тренера
        var isTrainerCheckbox = document.getElementById('id_is_trainer');
        if (isTrainerCheckbox) {
            isTrainerCheckbox.addEventListener('change', toggleTrainerFields);
        }
        
        // Также обрабатываем изменения при сабмите формы
        var form = document.querySelector('form');
        if (form) {
            form.addEventListener('submit', function() {
                var isTrainerCheckbox = document.getElementById('id_is_trainer');
                if (!isTrainerCheckbox.checked) {
                    // Если не тренер, очищаем обязательность полей тренера
                    var specialization = document.getElementById('id_specialization');
                    var workExperience = document.getElementById('id_work_experience');
                    
                    if (specialization) specialization.required = false;
                    if (workExperience) workExperience.required = false;
                }
            });
        }
    }, 100);
});