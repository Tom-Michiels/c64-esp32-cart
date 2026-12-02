idf_component_register(SRCS "main.c" "hal_esp32.c" "../../core/bus.c"
                       INCLUDE_DIRS "../../core" "."
                       PRIV_REQUIRES driver esp_timer hal soc
                       LDFRAGMENTS linker.lf)
