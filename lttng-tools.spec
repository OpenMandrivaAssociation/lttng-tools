%global _disable_rebuild_configure 1

Name:		lttng-tools
Version:	2.16.1
Release:	1
Summary:	LTTng control and utility programs
License:	GPLv2 and LGPLv2
Group:		Development/Tools
URL:		https://lttng.org
Source0:	https://lttng.org/files/lttng-tools/%{name}-%{version}.tar.bz2
Source1:	lttng-sessiond.service
Source2:	lttng-tools.sysusers.conf
BuildRequires:	make
BuildRequires:	gnu-config
BuildRequires:	swig
BuildRequires:	python-devel
BuildRequires:	pkgconfig(popt)
BuildRequires:	pkgconfig(libxml-2.0)
BuildRequires:	pkgconfig(liburcu) >= 0.14
BuildRequires:	pkgconfig(liburcu-cds) >= 0.14
BuildRequires:	pkgconfig(libkmod)
BuildRequires:	pkgconfig(lttng-ust) >= 2.16.0
BuildRequires:	pkgconfig(lttng-ust) < 2.17.0
Suggests:	babeltrace

%description
LTTng command-line tools and the session daemon. This is the control
interface for the LTTng kernel and userspace tracers.

%libpackage lttng-ctl 0

%package -n %mklibname -d lttng-ctl
Summary:	Development files for the LTTng control library
Group:		Development/C
Requires:	%{mklibname lttng-ctl} = %{EVRD}
Provides:	lttng-tools-devel = %{EVRD}

%description -n %mklibname -d lttng-ctl
Headers and the pkg-config file for liblttng-ctl.

%package -n python-lttng
Summary:	Python bindings for LTTng
Group:		Development/Python
Requires:	%{name} = %{EVRD}

%description -n python-lttng
Python bindings for the LTTng control library.

%prep
%autosetup -p1

%build
# The test suite needs babeltrace and is not run in the package build.
# RPM LDFLAGS include --no-undefined. The SWIG module references
# libpython symbols that the interpreter normally provides at load time.
python_libs=$(python-config --ldflags --embed)
sed -i "s|^_lttng_la_LDFLAGS = -module|& ${python_libs}|" extras/bindings/swig/python/Makefile.in
%configure \
	--disable-static \
	--disable-tests \
	--enable-python-bindings
%make_build

%install
%make_install
rm -f %{buildroot}%{_libdir}/*.la
rm -f %{buildroot}%{_libdir}/lttng/*.la
rm -f %{buildroot}%{python3_sitearch}/*.la

install -Dm 0644 %{SOURCE1} %{buildroot}%{_unitdir}/lttng-sessiond.service
install -Dm 0644 %{SOURCE2} %{buildroot}%{_sysusersdir}/lttng-tools.conf
install -Dm 0644 extras/lttng-bash_completion \
	%{buildroot}%{_datadir}/bash-completion/completions/lttng
cp -a README.adoc ChangeLog LICENSE %{buildroot}%{_docdir}/%{name}/

%files
%{_docdir}/%{name}
%{_bindir}/lttng
%{_bindir}/lttng-crash
%{_bindir}/lttng-relayd
%{_bindir}/lttng-sessiond
%dir %{_libdir}/lttng
%dir %{_libdir}/lttng/libexec
%{_libdir}/lttng/libexec/lttng-consumerd
%{_libdir}/lttng/*.so*
%{_mandir}/man1/lttng*
%{_mandir}/man7/lttng*
%{_mandir}/man8/lttng*
%{_datadir}/xml/lttng
%{_unitdir}/lttng-sessiond.service
%{_sysusersdir}/lttng-tools.conf
%{_datadir}/bash-completion/completions/lttng

%files -n %mklibname -d lttng-ctl
%{_includedir}/lttng
%{_libdir}/liblttng-ctl.so
%{_libdir}/pkgconfig/lttng-ctl.pc
%{_libdir}/pkgconfig/lttng-tpp-*.pc
%{_mandir}/man3/lttng*

%files -n python-lttng
%{python3_sitelib}/lttng.py
%{python3_sitelib}/__pycache__/lttng*
%{python3_sitearch}/_lttng.so*
