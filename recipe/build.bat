@echo on

:: the project defaults (gnu99, gnu++11) are not valid for cl.exe
meson setup build ^
    --prefix="%LIBRARY_PREFIX%" ^
    --buildtype=release ^
    --wrap-mode=nofallback ^
    -Dc_std=c11 ^
    -Dcpp_std=c++14 ^
    -Dlibrary_type=shared ^
    -Djpeg=enabled ^
    -Dvideo=false ^
    -Dnls=disabled ^
    -Dgtk=no ^
    -Dgir=false ^
    -Dpython=no ^
    -Dqt=false ^
    -Djava=disabled ^
    -Dimagemagick=disabled ^
    -Dxv=disabled ^
    -Dxshm=disabled ^
    -Dx11=disabled ^
    -Ddbus=disabled ^
    -Ddoc=false ^
    -Dbuild_tests=false
if errorlevel 1 exit /b 1

meson compile -C build
if errorlevel 1 exit /b 1

meson install -C build
if errorlevel 1 exit /b 1
