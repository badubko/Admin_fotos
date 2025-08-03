document.addEventListener('DOMContentLoaded', () => {
    const config = {};
    let originalConfig = {};
    let unsavedChanges = false;
    let currentPathForModal = '';

    const mainSaveBtn = document.getElementById('save-main-btn');
    const errorMessageDiv = document.getElementById('error-message');
    const loaders = {};

    function showErrorMessage(message) {
        errorMessageDiv.textContent = message;
        errorMessageDiv.style.display = 'block';
    }

    function hideErrorMessage() {
        errorMessageDiv.style.display = 'none';
    }

    function setSaveButtonState(isChanged) {
        unsavedChanges = isChanged;
        if (isChanged) {
            mainSaveBtn.classList.remove('green');
            mainSaveBtn.classList.add('red');
        } else {
            mainSaveBtn.classList.remove('red');
            mainSaveBtn.classList.add('green');
        }
    }

    function checkForChanges() {
        const currentConfigString = JSON.stringify(config);
        const originalConfigString = JSON.stringify(originalConfig);
        setSaveButtonState(currentConfigString !== originalConfigString);
    }

    function renderMainPanel() {
        document.getElementById(`get_ctime_${config.get_ctime_from_dir}`).checked = true;
        document.getElementById(`ignore_resized_${config.ignore_resized}`).checked = true;

        document.getElementById('sd_full_dir_value').textContent = config.sd_full_dir;
        document.getElementById('temp_struct_path_value').textContent = config.temp_struct_path;
        document.getElementById('files_to_ignore_path_value').textContent = config.files_to_ignore_path;

        const reposList = document.getElementById('repos_to_search_paths_list');
        reposList.innerHTML = '';
        if (config.repos_to_search_paths) {
            config.repos_to_search_paths.forEach(repo => {
                const li = document.createElement('li');
                li.textContent = repo;
                reposList.appendChild(li);
            });
        }
        checkForChanges();
    }

    // --- Backend API Functions (REAL) ---
    async function fetchConfigFromFile() {
        try {
            const response = await fetch('/api/get_config');
            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.message || 'Failed to fetch config.');
            }
            return await response.json();
        } catch (error) {
            console.error("Error fetching config:", error);
            throw new Error("Could not read or create define_dirs.py. Please check the 'Libraries' directory.");
        }
    }

    async function saveConfigToFile(newConfig) {
        try {
            const response = await fetch('/api/save_config', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(newConfig)
            });
            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.message || 'Failed to save config.');
            }
            return await response.json();
        } catch (error) {
            console.error("Error saving config:", error);
            throw new Error(error.message || "Could not save define_dirs.py. Check permissions.");
        }
    }

    async function listDirectories(path) {
        try {
            const response = await fetch(`/api/list_dirs?path=${encodeURIComponent(path)}`);
            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.message || 'Failed to list directories.');
            }
            return await response.json();
        } catch (error) {
            console.error("Error listing directories:", error);
            return { currentPath: path, directories: [] };
        }
    }

    async function createDirectory(path) {
        try {
            const response = await fetch('/api/create_dir', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ path: path })
            });
            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.message || 'Failed to create directory.');
            }
            return await response.json();
        } catch (error) {
            console.error("Error creating directory:", error);
            throw new Error(error.message || "Could not create directory.");
        }
    }

    // --- Modal Handling ---
    const modals = document.querySelectorAll('.modal');
    function openModal(modalId) {
        hideErrorMessage();
        modals.forEach(modal => modal.style.display = 'none');
        document.getElementById(modalId).style.display = 'flex';
    }

    function closeModal(modalId) {
        document.getElementById(modalId).style.display = 'none';
        hideErrorMessage();
    }

    async function loadDirectoryContent(path, listElement, selectionType, currentSelectedValue = '', predefinedBaseDir = '') {
        listElement.innerHTML = 'Loading directories...'; // Show loading message
        try {
            const parentPath = path.substring(0, path.lastIndexOf('/')) || '/';
            const data = await listDirectories(path);
            const directories = data.directories;
            const currentPath = data.currentPath;

            listElement.innerHTML = '';
            currentPathForModal = currentPath;

            if (currentPath !== '/' && currentPath !== predefinedBaseDir) {
                const parentDirItem = document.createElement('div');
                parentDirItem.classList.add('dir-item', 'parent-dir');
                parentDirItem.textContent = '..';
                parentDirItem.addEventListener('click', () => {
                    loadDirectoryContent(parentPath, listElement, selectionType, currentSelectedValue, predefinedBaseDir);
                });
                listElement.appendChild(parentDirItem);
            }

            if (directories.length === 0) {
                const noDirs = document.createElement('div');
                noDirs.classList.add('dir-item');
                noDirs.textContent = '(No subdirectories)';
                listElement.appendChild(noDirs);
            } else {
                directories.forEach(dir => {
                    const dirItem = document.createElement('div');
                    dirItem.classList.add('dir-item');
                    const fullDirPath = os.path.join(currentPath, dir);

                    const span = document.createElement('span');
                    span.textContent = dir;
                    span.addEventListener('click', () => {
                        loadDirectoryContent(fullDirPath, listElement, selectionType, currentSelectedValue, predefinedBaseDir);
                    });

                    if (selectionType === 'radio') {
                        const radio = document.createElement('input');
                        radio.type = 'radio';
                        radio.name = 'selected_dir';
                        radio.value = fullDirPath;
                        radio.checked = (fullDirPath === currentSelectedValue);
                        radio.addEventListener('change', () => {
                            currentSelectedValue = fullDirPath;
                        });
                        dirItem.appendChild(radio);
                        dirItem.appendChild(span);
                    } else if (selectionType === 'add') {
                        const addBtn = document.createElement('button');
                        addBtn.classList.add('add-btn');
                        addBtn.textContent = 'ADD';
                        addBtn.addEventListener('click', (e) => {
                            e.stopPropagation();
                            addRepoToList(fullDirPath);
                        });
                        dirItem.appendChild(span);
                        dirItem.appendChild(addBtn);
                    } else {
                        dirItem.appendChild(span);
                    }
                    listElement.appendChild(dirItem);
                });
            }
        } catch (error) {
            listElement.innerHTML = `Error: ${error.message}`;
            showErrorMessage(error.message);
        }
    }


    function renderReposEditList() {
        const reposEditList = document.getElementById('repos_edit_list');
        reposEditList.innerHTML = '';
        if (config.repos_to_search_paths) {
            config.repos_to_search_paths.forEach(repo => {
                const li = document.createElement('li');
                li.textContent = repo;
                const deleteBtn = document.createElement('button');
                deleteBtn.classList.add('delete-btn');
                deleteBtn.textContent = 'DELETE';
                deleteBtn.addEventListener('click', () => deleteRepoFromList(repo));
                li.appendChild(deleteBtn);
                reposEditList.appendChild(li);
            });
        }
    }

    function deleteRepoFromList(repoToDelete) {
        config.repos_to_search_paths = config.repos_to_search_paths.filter(repo => repo !== repoToDelete);
        renderReposEditList();
        setSaveButtonState(true);
    }

    function addRepoToList(newRepo) {
        if (!config.repos_to_search_paths.includes(newRepo)) {
            config.repos_to_search_paths.push(newRepo);
            setSaveButtonState(true);
            closeModal('add_new_repo_panel');
            renderReposEditList();
            openModal('repos_to_search_paths_panel');
        } else {
            showErrorMessage('Repository already exists in the list.');
        }
    }

    // --- Event Listeners and Initialization ---
    async function initializeConfigurator() {
        try {
            const fetchedConfig = await fetchConfigFromFile();
            Object.assign(config, fetchedConfig);
            Object.assign(originalConfig, JSON.parse(JSON.stringify(fetchedConfig)));
            renderMainPanel();
            hideErrorMessage();
        } catch (error) {
            showErrorMessage(error.message);
            document.querySelectorAll('.edit-btn, .radio-group input, #save-main-btn').forEach(el => el.disabled = true);
        }
    }

    document.querySelectorAll('input[name="get_ctime_from_dir"]').forEach(radio => {
        radio.addEventListener('change', (e) => {
            config.get_ctime_from_dir = (e.target.value === 'True');
            checkForChanges();
        });
    });

    document.querySelectorAll('input[name="ignore_resized"]').forEach(radio => {
        radio.addEventListener('change', (e) => {
            config.ignore_resized = (e.target.value === 'True');
            checkForChanges();
        });
    });

    mainSaveBtn.addEventListener('click', async () => {
        if (!unsavedChanges) {
            showErrorMessage("No changes to save.");
            return;
        }
        mainSaveBtn.disabled = true;
        hideErrorMessage();
        try {
            await saveConfigToFile(config);
            Object.assign(originalConfig, JSON.parse(JSON.stringify(config)));
            setSaveButtonState(false);
            showErrorMessage("Configuration saved successfully!");
        } catch (error) {
            showErrorMessage(error.message);
        } finally {
            mainSaveBtn.disabled = false;
        }
    });

    document.querySelectorAll('.edit-btn').forEach(button => {
        button.addEventListener('click', (e) => {
            const panelId = e.target.dataset.panel;
            let initialPath = '';
            if (panelId === 'sd_full_dir_panel') {
                initialPath = config.sd_full_dir || '/';
                loadDirectoryContent(initialPath, document.getElementById('sd_full_dir_list'), 'radio', initialPath);
            } else if (panelId === 'temp_struct_path_panel') {
                initialPath = config.temp_struct_path || '/';
                loadDirectoryContent(initialPath, document.getElementById('temp_struct_path_list'), 'radio', initialPath);
            } else if (panelId === 'repos_to_search_paths_panel') {
                renderReposEditList();
            }
            openModal(panelId);
        });
    });

    document.querySelectorAll('.modal .back-btn').forEach(button => {
        button.addEventListener('click', (e) => {
            const modalId = e.target.closest('.modal').id;
            closeModal(modalId);
            if (modalId === 'new_temp_dir_panel') {
                openModal('temp_struct_path_panel');
            }
            hideErrorMessage();
        });
    });

    document.querySelectorAll('.modal .save-modal-btn').forEach(button => {
        button.addEventListener('click', (e) => {
            const targetConfigKey = e.target.dataset.target;
            if (targetConfigKey === 'sd_full_dir' || targetConfigKey === 'temp_struct_path') {
                const selectedRadio = document.querySelector(`#${targetConfigKey}_panel input[name="selected_dir"]:checked`);
                if (selectedRadio) {
                    config[targetConfigKey] = selectedRadio.value;
                    document.getElementById(`${targetConfigKey}_value`).textContent = selectedRadio.value;
                    checkForChanges();
                    closeModal(`${targetConfigKey}_panel`);
                } else {
                    showErrorMessage("Please select a directory.");
                }
            } else if (targetConfigKey === 'repos_to_search_paths') {
                checkForChanges();
                closeModal('repos_to_search_paths_panel');
            }
        });
    });

    document.querySelector('#temp_struct_path_panel .new-dir-btn').addEventListener('click', () => {
        closeModal('temp_struct_path_panel');
        openModal('new_temp_dir_panel');
    });

    document.getElementById('create-new-dir-btn').addEventListener('click', async () => {
        const newDirPathInput = document.getElementById('new_temp_dir_path');
        const newDirPath = newDirPathInput.value.trim();
        if (!newDirPath) {
            showErrorMessage("Please enter a directory name.");
            return;
        }
        hideErrorMessage();
        try {
            await createDirectory(newDirPath);
            config.temp_struct_path = newDirPath;
            document.getElementById('temp_struct_path_value').textContent = newDirPath;
            checkForChanges();
            closeModal('new_temp_dir_panel');
            openModal('temp_struct_path_panel');
        } catch (error) {
            showErrorMessage(error.message);
        }
    });

    document.querySelector('#repos_to_search_paths_panel .add-new-repo-btn').addEventListener('click', () => {
        closeModal('repos_to_search_paths_panel');
        loadDirectoryContent(config.predefined_repo_base_dir, document.getElementById('add_repo_dir_list'), 'add', '');
        openModal('add_new_repo_panel');
    });

    const os = {
        path: {
            join: (path1, path2) => {
                if (path1.endsWith('/')) {
                    return path1 + path2;
                } else {
                    return path1 + '/' + path2;
                }
            }
        }
    };


    initializeConfigurator();
});
